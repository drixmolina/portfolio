# Backend Setup & Deployment Guide

Complete guide to set up and deploy the backend with all features.

## 📦 Package Contents

Your `backend-complete.zip` contains:
- `server.py` - Main FastAPI application
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template
- `README.md` - Detailed API documentation
- `test_api.sh` - Bash script to test all endpoints
- `example_client.py` - Python client examples
- `static/resume.txt` - Placeholder resume file

## 🚀 Quick Start

### 1. Extract the Backend
```bash
unzip backend-complete.zip
cd backend
```

### 2. Create Virtual Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables
```bash
# Create .env file
cat > .env << EOF
MONGO_URL="mongodb://localhost:27017"
DB_NAME="portfolio_db"
CORS_ORIGINS="*"
RESEND_API_KEY="your_resend_api_key_here"
SENDER_EMAIL="onboarding@resend.dev"
RECIPIENT_EMAIL="drixmolina31@gmail.com"
EOF
```

**Important:** Replace `your_resend_api_key_here` with your actual Resend API key.

### 5. Get Resend API Key

1. Go to https://resend.com and sign up
2. Navigate to Dashboard → API Keys
3. Click "Create API Key"
4. Copy the key (starts with `re_...`)
5. Paste it in your `.env` file

**Note:** In test mode, Resend only sends emails to verified addresses. Add `drixmolina31@gmail.com` in your Resend dashboard under "Domains" → "Verify Email".

### 6. Setup MongoDB

**Option A: Local MongoDB**
```bash
# Install MongoDB (Ubuntu/Debian)
sudo apt-get install mongodb

# Start MongoDB
sudo systemctl start mongodb
sudo systemctl enable mongodb
```

**Option B: MongoDB Atlas (Cloud)**
1. Go to https://www.mongodb.com/cloud/atlas
2. Create a free cluster
3. Get connection string
4. Update `MONGO_URL` in `.env`:
   ```
   MONGO_URL="mongodb+srv://username:password@cluster.mongodb.net/"
   ```

### 7. Add Your Resume

Replace the placeholder with your actual resume:
```bash
# Copy your resume to the static directory
cp /path/to/your/resume.pdf static/resume.pdf

# Or download from URL
curl -o static/resume.pdf https://yourwebsite.com/resume.pdf
```

Supported formats: `.pdf`, `.docx`, `.doc`, `.txt`

### 8. Start the Server

```bash
# Development mode (with auto-reload)
uvicorn server:app --host 0.0.0.0 --port 8001 --reload

# Production mode
uvicorn server:app --host 0.0.0.0 --port 8001 --workers 4
```

Server will be running at: `http://localhost:8001`

## 🧪 Testing

### Test All Endpoints
```bash
# Make script executable
chmod +x test_api.sh

# Run tests
./test_api.sh
```

### Test Individual Endpoints

**1. Test Contact Form**
```bash
curl -X POST http://localhost:8001/api/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "subject": "Test",
    "message": "Testing the contact form"
  }'
```

**2. Test Resume Download**
```bash
curl -O http://localhost:8001/api/resume/download
```

**3. Test Analytics**
```bash
curl http://localhost:8001/api/analytics
```

**4. View API Documentation**
Open in browser: http://localhost:8001/docs

## 📋 Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/` | Hello World |
| POST | `/api/contact` | Submit contact form |
| GET | `/api/contact/submissions` | Get all submissions (admin) |
| GET | `/api/resume/download` | Download resume |
| GET | `/api/analytics` | Get statistics |
| POST | `/api/status` | Create status check (legacy) |
| GET | `/api/status` | Get status checks (legacy) |

## 🔒 Security Setup

### 1. Update CORS for Production
In `.env`, replace:
```
CORS_ORIGINS="*"
```
With your actual domain:
```
CORS_ORIGINS="https://yourdomain.com,https://www.yourdomain.com"
```

### 2. Add Rate Limiting
```bash
pip install slowapi

# Add to server.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to contact endpoint
@api_router.post("/contact")
@limiter.limit("5/minute")
async def submit_contact_form(request: Request, input: ContactSubmissionCreate):
    # ... existing code
```

### 3. Add CAPTCHA (Recommended)
Consider adding Google reCAPTCHA or hCaptcha to the contact form to prevent spam.

## 🌐 Production Deployment

### Deploy to Ubuntu Server

1. **Install Dependencies**
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx mongodb
```

2. **Setup Application**
```bash
# Create app directory
sudo mkdir -p /var/www/backend
sudo chown $USER:$USER /var/www/backend

# Upload files
scp backend-complete.zip user@server:/var/www/
ssh user@server "cd /var/www && unzip backend-complete.zip"

# Setup virtual environment
cd /var/www/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Create Systemd Service**
```bash
sudo nano /etc/systemd/system/backend.service
```

Add:
```ini
[Unit]
Description=FastAPI Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/backend
Environment="PATH=/var/www/backend/venv/bin"
ExecStart=/var/www/backend/venv/bin/uvicorn server:app --host 0.0.0.0 --port 8001 --workers 4

[Install]
WantedBy=multi-user.target
```

4. **Start Service**
```bash
sudo systemctl daemon-reload
sudo systemctl start backend
sudo systemctl enable backend
sudo systemctl status backend
```

5. **Setup Nginx Reverse Proxy**
```bash
sudo nano /etc/nginx/sites-available/backend
```

Add:
```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/backend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

6. **Setup SSL with Let's Encrypt**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d api.yourdomain.com
```

### Deploy to Heroku

1. **Install Heroku CLI**
```bash
curl https://cli-assets.heroku.com/install.sh | sh
heroku login
```

2. **Create Heroku App**
```bash
cd backend
heroku create your-backend-api
```

3. **Add MongoDB**
```bash
heroku addons:create mongolab:sandbox
```

4. **Set Environment Variables**
```bash
heroku config:set RESEND_API_KEY="your_key"
heroku config:set SENDER_EMAIL="onboarding@resend.dev"
heroku config:set RECIPIENT_EMAIL="drixmolina31@gmail.com"
heroku config:set CORS_ORIGINS="https://yourfrontend.com"
```

5. **Create Procfile**
```bash
echo "web: uvicorn server:app --host 0.0.0.0 --port \$PORT" > Procfile
```

6. **Deploy**
```bash
git init
git add .
git commit -m "Initial commit"
heroku git:remote -a your-backend-api
git push heroku main
```

### Deploy to Docker

1. **Create Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8001

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8001"]
```

2. **Build & Run**
```bash
docker build -t backend-api .
docker run -d -p 8001:8001 --env-file .env backend-api
```

## 📊 Monitoring

### Check Logs
```bash
# If using systemd
sudo journalctl -u backend -f

# If using supervisor
tail -f /var/log/supervisor/backend.err.log
```

### Database Monitoring
```bash
# Connect to MongoDB
mongosh

# Use database
use portfolio_db

# Check collections
show collections

# View contact submissions
db.contact_submissions.find().pretty()

# View resume downloads
db.resume_downloads.find().pretty()
```

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check logs
tail -f /var/log/supervisor/backend.err.log

# Common issues:
# 1. Missing dependencies - run: pip install -r requirements.txt
# 2. MongoDB not running - run: sudo systemctl start mongodb
# 3. Port already in use - check: lsof -i :8001
```

### Email not sending
```bash
# Check Resend API key
echo $RESEND_API_KEY

# Verify email address in Resend dashboard
# Test mode only sends to verified addresses

# Check backend logs for email errors
tail -f /var/log/supervisor/backend.err.log | grep -i email
```

### CORS errors
```bash
# Update CORS_ORIGINS in .env
CORS_ORIGINS="https://yourdomain.com"

# Restart backend
sudo supervisorctl restart backend
```

### Resume download 404
```bash
# Check if resume file exists
ls -la static/resume.*

# Add resume if missing
cp /path/to/resume.pdf static/resume.pdf

# Check file permissions
chmod 644 static/resume.*
```

## 📝 Next Steps

1. **Add Authentication**: Implement JWT authentication for admin endpoints
2. **Add Pagination**: Add pagination to submissions endpoint
3. **Add Filtering**: Add date range filtering to analytics
4. **Add Export**: Add CSV/Excel export for submissions
5. **Add Webhooks**: Add webhook notifications for new submissions
6. **Add Tests**: Write unit tests using pytest
7. **Add CI/CD**: Setup GitHub Actions for automated deployment

## 📞 Support

For issues or questions:
- Check the API docs: http://localhost:8001/docs
- Review the README.md
- Check backend logs
- Test endpoints using test_api.sh

## 📄 License

MIT License - Feel free to use this backend for any project!
