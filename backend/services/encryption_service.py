from cryptography.fernet import Fernet
import os

FERNET_KEY = os.getenv("FERNET_KEY", "")

if not FERNET_KEY:
    FERNET_KEY = Fernet.generate_key().decode()
    # Write the key back if not set
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            content = f.read()
        if "FERNET_KEY=" in content:
            content = content.replace("FERNET_KEY=", f"FERNET_KEY={FERNET_KEY}", 1)
            with open(env_path, "w") as f:
                f.write(content)

fernet = Fernet(FERNET_KEY.encode() if isinstance(FERNET_KEY, str) else FERNET_KEY)


def encrypt_value(value: str) -> str:
    if not value:
        return ""
    return fernet.encrypt(value.encode()).decode()


def decrypt_value(encrypted: str) -> str:
    if not encrypted:
        return ""
    return fernet.decrypt(encrypted.encode()).decode()
