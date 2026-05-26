import requests
r = requests.post('http://localhost:8000/auth/register', json={
    'full_name': 'Test User',
    'email': 'testdebug@test.com',
    'password': 'Test123!',
    'household_name': 'Test',
    'currency': 'PKR'
})
print(f"Status: {r.status_code}")
print(f"Response: {r.text}")
