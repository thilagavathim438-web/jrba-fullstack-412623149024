
import urllib.request
import urllib.error
import json

url = "http://127.0.0.1:5000/api/auth/register"

data = {
    "name": "Test User",
    "email": "testuser2026@example.com",
    "password": "Test1234"
}

req = urllib.request.Request(
    url,
    data=json.dumps(data).encode(),
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    response = urllib.request.urlopen(req)
    print(response.status)
    print(response.read().decode())
except urllib.error.HTTPError as e:
    print(e.code)
    print(e.read().decode())
