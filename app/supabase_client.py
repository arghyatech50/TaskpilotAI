
import os

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()


def get_config(key: str):
    """
    Read credentials from:
    1. Local .env file
    2. Streamlit Cloud Secrets
    """

    value = os.getenv(key)

    if value:
        return value

    try:
        return st.secrets.get(key)

    except Exception:
        return None


# ==========================================
# SUPABASE CREDENTIALS
# ==========================================

SUPABASE_URL = get_config("SUPABASE_URL")
SUPABASE_KEY = get_config("SUPABASE_KEY")


# ==========================================
# CREATE SUPABASE CLIENT
# ==========================================

supabase: Client | None = None

if SUPABASE_URL and SUPABASE_KEY:

    supabase = create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )

else:
    print("Supabase credentials are missing!")
