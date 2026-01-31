# Backend API Documentation

Complete FastAPI backend with contact form, email notifications, resume download, and analytics.

## Features

### 1. Contact Form API
- **POST** `/api/contact` - Submit contact form
- **GET** `/api/contact/submissions` - Get all submissions (admin)

### 2. Resume Download API
- **GET** `/api/resume/download` - Download resume file with analytics tracking

### 3. Profile Picture API
- **GET** `/api/profile-picture` - Get profile picture

### 4. Analytics API
- **GET** `/api/analytics` - Get statistics (total/recent submissions and downloads)

### 4. Legacy Status Check API
- **POST** `/api/status` - Create status check
- **GET** `/api/status` - Get all status checks

## Setup Instructions

### 1. Install Dependencies
```bash
cd /app/backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Edit `/app/backend/.env`:
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
RESEND_API_KEY="your_resend_api_key_here"
SENDER_EMAIL="onboarding@resend.dev"
RECIPIENT_EMAIL="drixmolina31@gmail.com"
```

**Get Resend API Key:**
1. Sign up at https://resend.com
2. Go to Dashboard → API Keys
3. Create a new API key
4. Replace `your_resend_api_key_here` with your actual key

**Note:** In Resend test mode, emails only go to verified addresses. Add your email in the Resend dashboard.

### 3. Add Your Resume

Replace the placeholder resume:
```bash
# Place your resume file in the static directory
cp /path/to/your/resume.pdf /app/backend/static/resume.pdf
# or
cp /path/to/your/resume.docx /app/backend/static/resume.docx
```

The API will automatically detect and serve any file matching `resume.*` pattern.

### 4. Start the Server

```bash
# Using supervisor (recommended)
sudo supervisorctl restart backend

# Or manually (for development)
cd /app/backend
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

## API Endpoints

### Contact Form

**Submit Contact Form**
```bash
POST /api/contact
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "subject": "Inquiry about your services",
  "message": "I would like to discuss a potential project..."
}

Response: 200 OK
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "John Doe",
  "email": "john@example.com",
  "subject": "Inquiry about your services",
  "message": "I would like to discuss a potential project...",
  "timestamp": "2025-08-15T10:30:00Z",
  "status": "new"
}
```

**Get All Submissions (Admin)**
```bash
GET /api/contact/submissions?limit=100

Response: 200 OK
[
  {
    "id": "...",
    "name": "John Doe",
    "email": "john@example.com",
    "subject": "...",
    "message": "...",
    "timestamp": "2025-08-15T10:30:00Z",
    "status": "new"
  },
  ...
]
```

### Resume Download

**Download Resume**
```bash
GET /api/resume/download

Response: 200 OK (File Download)
Content-Type: application/pdf
Content-Disposition: attachment; filename="resume.pdf"
```

This endpoint:
- Serves the resume file from `/app/backend/static/`
- Tracks download analytics (IP, user agent, timestamp)
- Supports any resume format (.pdf, .docx, etc.)

### Analytics

**Get Analytics**
```bash
GET /api/analytics

Response: 200 OK
{
  "total_contact_submissions": 45,
  "total_resume_downloads": 128,
  "recent_submissions": 5,
  "recent_downloads": 12
}
```

- `recent_*` counts are for the last 7 days

## Database Collections

### contact_submissions
```javascript
{
  "id": "uuid",
  "name": "string",
  "email": "string",
  "subject": "string",
  "message": "string",
  "timestamp": "ISO datetime string",
  "status": "new" | "read" | "replied"
}
```

### resume_downloads
```javascript
{
  "id": "uuid",
  "ip_address": "string",
  "user_agent": "string",
  "timestamp": "ISO datetime string"
}
```

### status_checks (legacy)
```javascript
{
  "id": "uuid",
  "client_name": "string",
  "timestamp": "ISO datetime string"
}
```

## Email Notifications

When a contact form is submitted:
1. Data is saved to MongoDB
2. Email notification is sent to `RECIPIENT_EMAIL`
3. Email contains: name, email, subject, message, timestamp

**Email HTML Template** is formatted with:
- Professional styling
- Highlighted message section
- Sender information
- Timestamp

If email sending fails, the form submission still succeeds (email is non-blocking).

## Testing

### Test Contact Form
```bash
curl -X POST http://localhost:8001/api/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "subject": "Test Subject",
    "message": "Test message content"
  }'
```

### Test Resume Download
```bash
curl -O http://localhost:8001/api/resume/download
```

### Test Analytics
```bash
curl http://localhost:8001/api/analytics
```

## Error Handling

All endpoints return proper HTTP status codes:
- `200` - Success
- `404` - Not Found (e.g., resume file missing)
- `422` - Validation Error (invalid input)
- `500` - Server Error

Error response format:
```json
{
  "detail": "Error message here"
}
```

## Security Considerations

1. **Rate Limiting**: Consider adding rate limiting to contact form endpoint
2. **CAPTCHA**: Add reCAPTCHA or similar to prevent spam
3. **Email Validation**: Already implemented with Pydantic EmailStr
4. **Input Sanitization**: Pydantic models validate all inputs
5. **CORS**: Configure properly for production (not "*")

## Production Deployment

Before deploying to production:

1. **Update CORS_ORIGINS** in `.env`:
   ```
   CORS_ORIGINS="https://yourdomain.com,https://www.yourdomain.com"
   ```

2. **Add Rate Limiting**: Install `slowapi` or use FastAPI middleware

3. **Add CAPTCHA**: Integrate Google reCAPTCHA or similar

4. **Monitor Logs**: Check `/var/log/supervisor/backend.err.log` for errors

5. **Backup Database**: Setup MongoDB backups

6. **Use HTTPS**: Ensure SSL/TLS is configured

## Troubleshooting

### Email not sending
- Check `RESEND_API_KEY` is correct
- Verify sender email is verified in Resend dashboard
- Check logs: `tail -f /var/log/supervisor/backend.err.log`

### Resume download fails
- Ensure resume file exists in `/app/backend/static/`
- Check file permissions: `chmod 644 /app/backend/static/resume.*`

### MongoDB connection issues
- Verify MongoDB is running: `sudo systemctl status mongodb`
- Check `MONGO_URL` in `.env`

### CORS errors
- Update `CORS_ORIGINS` in `.env` to include your frontend URL
- Restart backend: `sudo supervisorctl restart backend`

## License

MIT
