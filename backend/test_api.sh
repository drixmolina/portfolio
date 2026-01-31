#!/bin/bash

# API Testing Script
# Run this to test all backend endpoints

BASE_URL="http://localhost:8001/api"

echo "========================================="
echo "Backend API Test Suite"
echo "========================================="
echo ""

# Test 1: Hello World
echo "1. Testing Hello World endpoint..."
curl -s -X GET "$BASE_URL/" | jq .
echo ""

# Test 2: Submit Contact Form
echo "2. Testing Contact Form submission..."
curl -s -X POST "$BASE_URL/contact" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john.doe@example.com",
    "subject": "Inquiry about services",
    "message": "I would like to know more about your services and pricing."
  }' | jq .
echo ""

# Test 3: Get Contact Submissions
echo "3. Testing Get Contact Submissions..."
curl -s -X GET "$BASE_URL/contact/submissions?limit=10" | jq .
echo ""

# Test 4: Download Resume
echo "4. Testing Resume Download..."
curl -s -X GET "$BASE_URL/resume/download" -o downloaded_resume.txt
if [ -f downloaded_resume.txt ]; then
  echo "✓ Resume downloaded successfully"
  ls -lh downloaded_resume.txt
  rm downloaded_resume.txt
else
  echo "✗ Resume download failed"
fi
echo ""

# Test 5: Get Profile Picture
echo "5. Testing Profile Picture..."
curl -s -X GET "$BASE_URL/profile-picture" -o downloaded_profile.png
if [ -f downloaded_profile.png ]; then
  echo "✓ Profile picture downloaded successfully"
  ls -lh downloaded_profile.png
  rm downloaded_profile.png
else
  echo "✗ Profile picture download failed"
fi
echo ""

# Test 6: Get Analytics
echo "6. Testing Analytics endpoint..."
curl -s -X GET "$BASE_URL/analytics" | jq .
echo ""

# Test 6: Legacy Status Check
echo "6. Testing Legacy Status Check..."
curl -s -X POST "$BASE_URL/status" \
  -H "Content-Type: application/json" \
  -d '{
    "client_name": "Test Client"
  }' | jq .
echo ""

echo "========================================="
echo "All tests completed!"
echo "========================================="
