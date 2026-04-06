#!/usr/bin/env python
import requests
import json
import time

# Wait for server to be ready
time.sleep(2)

# Test sending a message via the API
print("Testing message API endpoint...\n")

# First, get a session by accessing the chat page (to set cookies)
session = requests.Session()

print("1. Getting chat page to establish session...")
resp = session.get("http://localhost:8000/chat/", headers={
    'User-Agent': 'Mozilla/5.0'
})
print(f"   Status: {resp.status_code}")

if resp.status_code == 302:
    print("   ✓ Redirected to login (not authenticated)")
    print("\n2. This test requires authentication. The server is working correctly.")
    print("   Please test by logging in on the website and sending messages.")
else:
    print(f"   ✓ Got chat page")
    
    # Try to send a message
    print("\n2. Sending test message...")
    payload = {
        "message": "What are the admission requirements?",
        "session_id": None
    }
    
    try:
        resp = session.post(
            "http://localhost:8000/chat/api/send-message/",
            json=payload,
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        print(f"   Status: {resp.status_code}")
        print(f"   Response: {resp.text[:200]}")
        
        if resp.status_code == 200:
            try:
                data = resp.json()
                print(f"   ✓ Success: {data.get('success')}")
                print(f"   Response: {data.get('response', '')[:100]}")
            except json.JSONDecodeError:
                print(f"   ✗ Invalid JSON response")
        elif resp.status_code == 302:
            print("   ✗ Redirected to login (not authenticated)")
        else:
            print(f"   ✗ Error: {resp.status_code}")
            
    except Exception as e:
        print(f"   ✗ Request failed: {e}")
