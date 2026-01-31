"""
Python Client Examples for Backend API
Demonstrates how to use the backend API from Python applications
"""

import requests
import json
from typing import Dict, List, Optional

class BackendClient:
    """Client for interacting with the backend API"""
    
    def __init__(self, base_url: str = "http://localhost:8001/api"):
        self.base_url = base_url
        
    def submit_contact_form(self, name: str, email: str, subject: str, message: str) -> Dict:
        """Submit a contact form"""
        url = f"{self.base_url}/contact"
        payload = {
            "name": name,
            "email": email,
            "subject": subject,
            "message": message
        }
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_contact_submissions(self, limit: int = 100) -> List[Dict]:
        """Get all contact form submissions (admin)"""
        url = f"{self.base_url}/contact/submissions"
        params = {"limit": limit}
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def download_resume(self, output_path: str = "resume.pdf") -> bool:
        """Download resume file"""
        url = f"{self.base_url}/resume/download"
        response = requests.get(url)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
        return True
    
    def get_analytics(self) -> Dict:
        """Get analytics data"""
        url = f"{self.base_url}/analytics"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    
    def create_status_check(self, client_name: str) -> Dict:
        """Create a status check (legacy)"""
        url = f"{self.base_url}/status"
        payload = {"client_name": client_name}
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_status_checks(self) -> List[Dict]:
        """Get all status checks (legacy)"""
        url = f"{self.base_url}/status"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()


def main():
    """Example usage"""
    client = BackendClient()
    
    print("=" * 50)
    print("Backend API Client Examples")
    print("=" * 50)
    print()
    
    # Example 1: Submit contact form
    print("1. Submitting contact form...")
    try:
        result = client.submit_contact_form(
            name="Jane Smith",
            email="jane.smith@example.com",
            subject="Project Inquiry",
            message="I'm interested in collaborating on a project."
        )
        print(f"✓ Contact form submitted successfully")
        print(f"  ID: {result['id']}")
        print(f"  Timestamp: {result['timestamp']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    print()
    
    # Example 2: Get contact submissions
    print("2. Getting contact submissions...")
    try:
        submissions = client.get_contact_submissions(limit=5)
        print(f"✓ Retrieved {len(submissions)} submissions")
        for i, sub in enumerate(submissions[:3], 1):
            print(f"  {i}. {sub['name']} - {sub['subject']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    print()
    
    # Example 3: Download resume
    print("3. Downloading resume...")
    try:
        client.download_resume("downloaded_resume.pdf")
        print(f"✓ Resume downloaded successfully")
    except Exception as e:
        print(f"✗ Error: {e}")
    print()
    
    # Example 4: Get analytics
    print("4. Getting analytics...")
    try:
        analytics = client.get_analytics()
        print(f"✓ Analytics retrieved:")
        print(f"  Total contact submissions: {analytics['total_contact_submissions']}")
        print(f"  Total resume downloads: {analytics['total_resume_downloads']}")
        print(f"  Recent submissions (7 days): {analytics['recent_submissions']}")
        print(f"  Recent downloads (7 days): {analytics['recent_downloads']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    print()
    
    print("=" * 50)
    print("All examples completed!")
    print("=" * 50)


if __name__ == "__main__":
    main()
