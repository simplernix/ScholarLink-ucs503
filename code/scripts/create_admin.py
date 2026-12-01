"""Provision an administrator locally; never expose public admin registration."""
from getpass import getpass
from app import models
from app.core.db import SessionLocal
from app.core.enums import UserRole
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from pydantic import EmailStr, TypeAdapter

def main():
    email = str(TypeAdapter(EmailStr).validate_python(input('Admin email: ').strip())).lower()
    name = input('Full name: ').strip()
    password = getpass('Password (8+ characters): ')
    if not name or len(name)>255 or len(password)<8 or len(password.encode())>72:
        raise SystemExit('Invalid name or password length (8 characters minimum, 72 bytes maximum).')
    if password != getpass('Confirm password: '):
        raise SystemExit('Passwords do not match.')
    with SessionLocal() as db:
        repo = UserRepository(db)
        if repo.get_by_email(email):
            raise SystemExit('Email already exists; choose a new email.')
        repo.create(email=email, full_name=name, hashed_password=hash_password(password), role=UserRole.ADMIN, institutional_email_domain=email.split('@')[-1])
    print('Administrator created. Sign in using the normal login page.')

if __name__ == '__main__':
    main()
