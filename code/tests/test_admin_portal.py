from app.core.enums import UserRole

def test_admin_list_and_reactivate(client, make_user):
    make_user(email='portaladmin@university.edu', password='password123', role=UserRole.ADMIN)
    target = make_user(email='portalstudent@university.edu', password='password123')
    token = client.post('/auth/login', json={'email':'portaladmin@university.edu','password':'password123'}).json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    assert client.get('/admin/users').status_code == 401
    response = client.get('/admin/users', headers=headers)
    assert response.status_code == 200
    assert any(u['id'] == str(target.id) and 'hashed_password' not in u for u in response.json())
    assert client.post(f'/admin/users/{target.id}/deactivate', headers=headers).json()['is_active'] is False
    assert client.post(f'/admin/users/{target.id}/reactivate', headers=headers).json()['is_active'] is True

def test_public_admin_registration_denied(client):
    assert client.post('/auth/register', json={'email':'newadmin@university.edu','password':'password123','full_name':'New Admin','role':'admin'}).status_code == 403
