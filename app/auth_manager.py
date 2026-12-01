
import os

from dotenv import load_dotenv
from supabase import create_client, Client


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Local Streamlit application URL
REDIRECT_URL = "http://localhost:8560"


# ==========================================
# CREATE AUTH CLIENT
# ==========================================

def create_auth_client() -> Client:

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials are missing!")

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )


# ==========================================
# REGISTER USER
# ==========================================

def register_user(client, full_name, email, password):

    return client.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": full_name
            },
            "email_redirect_to": REDIRECT_URL
        }
    })


# ==========================================
# LOGIN USER
# ==========================================

def login_user(client, email, password):

    return client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })


# ==========================================
# LOGOUT USER
# ==========================================

def logout_user(client):

    return client.auth.sign_out()


# ==========================================
# GET CURRENT SESSION
# ==========================================

def get_current_session(client):

    try:
        return client.auth.get_session()

    except Exception:
        return None


# ==========================================
# GET CURRENT USER
# ==========================================

def get_current_user(client):

    session = get_current_session(client)

    if session is None:
        return None

    return session.user


# ==========================================
# REFRESH AUTH SESSION
# ==========================================

def refresh_auth_session(client):

    try:
        return client.auth.refresh_session()

    except Exception:
        return None
