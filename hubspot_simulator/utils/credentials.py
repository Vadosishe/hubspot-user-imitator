import json
import base64
import os
import logging
import config

logger = logging.getLogger(__name__)
_CREDS_FILE = "credentials.enc"
_KEY = b"hubspot_sim_2024"

def _xor_bytes(data, key):
    return bytes(d ^ key[i % len(key)] for i, d in enumerate(data))

def save_credentials(profile_name, email, password):
    profile_path = config.PROFILE_DIR / profile_name
    os.makedirs(profile_path, exist_ok=True)
    creds = json.dumps({"email": email, "password": password}).encode("utf-8")
    encrypted = base64.b64encode(_xor_bytes(creds, _KEY)).decode("ascii")
    with open(profile_path / _CREDS_FILE, "w") as f: f.write(encrypted)
    logger.info(f"Креденшалы сохранены для {profile_name}")

def load_credentials(profile_name):
    creds_path = config.PROFILE_DIR / profile_name / _CREDS_FILE
    if not creds_path.exists(): return None
    try:
        with open(creds_path, "r") as f: encrypted = f.read()
        decrypted = _xor_bytes(base64.b64decode(encrypted), _KEY)
        return json.loads(decrypted.decode("utf-8"))
    except: return None
