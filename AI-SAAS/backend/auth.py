import bcrypt
from backend.database import get_user_by_email, create_user

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def register_user(name: str, email: str, password: str):
    # Check if user exists
    existing = get_user_by_email(email)
    if existing:
        return False, "Email already registered"

    # Hash password
    hashed = hash_password(password)

    # Create user
    success = create_user(name, email, hashed)
    if success:
        return True, "Registration successful"
    return False, "Registration failed"

def login_user(email: str, password: str):
    user = get_user_by_email(email)
    if not user:
        return False, "Email not found"

    if not verify_password(password, user[3]):
        return False, "Wrong password"

    return True, user