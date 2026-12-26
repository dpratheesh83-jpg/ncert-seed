"""Provision an admin account interactively; admin emails cannot self-register."""
import getpass
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.config import ADMIN_EMAILS
from app.services.accounts import create_user

def main() -> None:
    email = input("Configured admin email: ").strip().casefold()
    if email not in ADMIN_EMAILS:
        raise SystemExit("Email is not listed in VINAVAL_ADMIN_EMAILS")
    password = getpass.getpass("Admin password (10+ characters): ")
    confirm = getpass.getpass("Confirm password: ")
    if password != confirm or len(password) < 10:
        raise SystemExit("Passwords must match and be at least 10 characters")
    try:
        user = create_user(email, password)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Provisioned admin account {user['email']} ({user['id']})")

if __name__ == "__main__":
    main()
