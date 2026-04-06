import os
import requests
from urllib.parse import urljoin

os.chdir(r"c:\Users\asus\OneDrive - Manila Adventist College\Desktop\assurance project")
base = 'http://127.0.0.1:8000'

s = requests.Session()
print('login page', s.get(urljoin(base, '/accounts/login/')).status_code)

r = s.post(urljoin(base, '/accounts/login/'), data={'username': 'admin', 'password': 'password123'}, allow_redirects=False)
print('login', r.status_code, r.headers.get('location'))

for m in ['hello', 'what courses or programs does your school offer?']:
    rr = s.post(urljoin(base, '/chat/api/send-message/'), json={'message': m, 'session_id': None})
    print('msg', m, 'status', rr.status_code)
    print('body', rr.text)
