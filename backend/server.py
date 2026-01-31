from fastapi import FastAPI, APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import asyncio
import resend


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Resend configuration
resend.api_key = os.environ.get('RESEND_API_KEY', '')
SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'onboarding@resend.dev')
RECIPIENT_EMAIL = os.environ.get('RECIPIENT_EMAIL', 'drixmolina31@gmail.com')

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Static files directory for resume
STATIC_DIR = ROOT_DIR / 'static'
STATIC_DIR.mkdir(exist_ok=True)


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class ContactSubmission(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    subject: str
    message: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "new"  # new, read, replied

class ContactSubmissionCreate(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str

class ResumeDownload(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AnalyticsResponse(BaseModel):
    total_contact_submissions: int
    total_resume_downloads: int
    recent_submissions: int  # Last 7 days
    recent_downloads: int  # Last 7 days


# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# ============= CONTACT FORM ENDPOINTS =============

@api_router.post("/contact", response_model=ContactSubmission)
async def submit_contact_form(input: ContactSubmissionCreate):
    """Submit a contact form and send email notification"""
    try:
        # Create contact submission object
        contact_dict = input.model_dump()
        contact_obj = ContactSubmission(**contact_dict)
        
        # Convert to dict and serialize datetime to ISO string for MongoDB
        doc = contact_obj.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        
        # Save to database
        await db.contact_submissions.insert_one(doc)
        
        # Send email notification asynchronously
        if resend.api_key:
            try:
                html_content = f"""
                <html>
                    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                        <h2 style="color: #2563eb;">New Contact Form Submission</h2>
                        <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                            <p><strong>Name:</strong> {input.name}</p>
                            <p><strong>Email:</strong> {input.email}</p>
                            <p><strong>Subject:</strong> {input.subject}</p>
                            <p><strong>Message:</strong></p>
                            <p style="background-color: white; padding: 15px; border-radius: 4px; border-left: 4px solid #2563eb;">
                                {input.message}
                            </p>
                        </div>
                        <p style="color: #6b7280; font-size: 12px;">
                            Submitted at: {contact_obj.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}
                        </p>
                    </body>
                </html>
                """
                
                email_params = {
                    "from": SENDER_EMAIL,
                    "to": [RECIPIENT_EMAIL],
                    "subject": f"New Contact Form: {input.subject}",
                    "html": html_content
                }
                
                # Run sync SDK in thread to keep FastAPI non-blocking
                await asyncio.to_thread(resend.Emails.send, email_params)
                logger.info(f"Email notification sent to {RECIPIENT_EMAIL}")
            except Exception as e:
                logger.error(f"Failed to send email notification: {str(e)}")
                # Don't fail the request if email fails
        
        return contact_obj
    except Exception as e:
        logger.error(f"Failed to submit contact form: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to submit contact form: {str(e)}")

@api_router.get("/contact/submissions", response_model=List[ContactSubmission])
async def get_contact_submissions(limit: int = 100):
    """Get all contact form submissions (admin endpoint)"""
    try:
        submissions = await db.contact_submissions.find({}, {"_id": 0}).sort("timestamp", -1).to_list(limit)
        
        # Convert ISO string timestamps back to datetime objects
        for submission in submissions:
            if isinstance(submission['timestamp'], str):
                submission['timestamp'] = datetime.fromisoformat(submission['timestamp'])
        
        return submissions
    except Exception as e:
        logger.error(f"Failed to retrieve contact submissions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve submissions: {str(e)}")

# ============= RESUME DOWNLOAD ENDPOINTS =============

@api_router.get("/resume/download")
async def download_resume(request: Request):
    """Download resume file and track analytics"""
    try:
        # Look for resume file in static directory
        resume_files = list(STATIC_DIR.glob("resume.*"))
        
        if not resume_files:
            raise HTTPException(status_code=404, detail="Resume file not found")
        
        resume_file = resume_files[0]
        
        # Track download in database
        download_obj = ResumeDownload(
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent", "Unknown")
        )
        
        doc = download_obj.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.resume_downloads.insert_one(doc)
        
        # Return file
        return FileResponse(
            path=str(resume_file),
            media_type='application/pdf' if resume_file.suffix == '.pdf' else 'application/octet-stream',
            filename=f"resume{resume_file.suffix}"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to download resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to download resume: {str(e)}")

@api_router.get("/profile-picture")
async def get_profile_picture():
    """Get profile picture"""
    try:
        profile_pic = STATIC_DIR / "profile-picture.png"
        
        if not profile_pic.exists():
            raise HTTPException(status_code=404, detail="Profile picture not found")
        
        return FileResponse(
            path=str(profile_pic),
            media_type='image/png',
            filename="profile-picture.png"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get profile picture: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get profile picture: {str(e)}")

# ============= ANALYTICS ENDPOINTS =============

@api_router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics():
    """Get analytics data"""
    try:
        # Total counts
        total_submissions = await db.contact_submissions.count_documents({})
        total_downloads = await db.resume_downloads.count_documents({})
        
        # Recent counts (last 7 days)
        seven_days_ago = datetime.now(timezone.utc).timestamp() - (7 * 24 * 60 * 60)
        seven_days_ago_iso = datetime.fromtimestamp(seven_days_ago, tz=timezone.utc).isoformat()
        
        recent_submissions = await db.contact_submissions.count_documents({
            "timestamp": {"$gte": seven_days_ago_iso}
        })
        recent_downloads = await db.resume_downloads.count_documents({
            "timestamp": {"$gte": seven_days_ago_iso}
        })
        
        return AnalyticsResponse(
            total_contact_submissions=total_submissions,
            total_resume_downloads=total_downloads,
            recent_submissions=recent_submissions,
            recent_downloads=recent_downloads
        )
    except Exception as e:
        logger.error(f"Failed to retrieve analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve analytics: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()