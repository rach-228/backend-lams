import requests
import json

# Test de l'endpoint de commentaire
url = "http://127.0.0.1:8000/api/comment/36/"
headers = {
    "Content-Type": "application/json",
    # Token de test (à remplacer avec un vrai token)
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzM3MDQ5MjM5LCJpYXQiOjE3MzcwNDU2MzksImp0aSI6IjJkMzBkNzY5ZjJmNzQyMzE5MjM5ZjM5MjM5ZjM5MjMiLCJ1c2VyX2lkIjozfQ.abc123"
}
data = {
    "content": "test commentaire debug"
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
