
import streamlit as st

from app.auth_manager import (
    create_auth_client,
    register_user,
    login_user,
    logout_user,
    get_current_session,
    get_current_user
)


# ==========================================
# AUTHENTICATION UI
# ==========================================

def render_auth_ui():

    # Create client for this Streamlit session.
    if "auth_client" not in st.session_state:

        try:
            st.session_state.auth_client = create_auth_client()

        except Exception as e:
            st.error(f"Supabase configuration error: {e}")
            return False, None, None

    client = st.session_state.auth_client

    # ======================================
    # CHECK AUTHENTICATED SESSION
    # ======================================

    if st.session_state.get("auth_session"):

        session = get_current_session(client)

        if session and session.user:

            st.session_state.auth_session = session
            st.session_state.auth_user = session.user

            return True, client, session.user

        # Session is no longer valid.
        st.session_state.pop("auth_user", None)
        st.session_state.pop("auth_session", None)

    # ======================================
    # PAGE DESIGN
    # ======================================

    st.markdown("""
        <style>
        .auth-container {
            max-width: 650px;
            margin: 35px auto;
            padding: 30px;
            border-radius: 18px;
            background: linear-gradient(145deg,#172033,#111827);
            border: 1px solid #334155;
        }

        .auth-title {
            text-align: center;
            font-size: 34px;
            font-weight: 800;
            color: #60A5FA;
            margin-bottom: 5px;
        }

        .auth-subtitle {
            text-align: center;
            color: #CBD5E1;
            font-size: 15px;
            margin-bottom: 25px;
        }

        .auth-footer {
            text-align: center;
            color: #94A3B8;
            font-size: 12px;
            margin-top: 25px;
        }
        </style>

        <div class="auth-container">
            <div class="auth-title">TaskPilot AI</div>
            <div class="auth-subtitle">
                Organize tasks. Collaborate. Stay productive.
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ======================================
    # LOGIN AND SIGNUP TABS
    # ======================================

    login_tab, signup_tab = st.tabs([
        "🔐 Login",
        "📝 Create Account"
    ])

    # ======================================
    # LOGIN
    # ======================================

    with login_tab:

        st.subheader("Welcome Back!")

        with st.form("login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            login_button = st.form_submit_button(
                "Login to TaskPilot AI",
                use_container_width=True
            )

            if login_button:

                if not email.strip() or not password:
                    st.warning("Please enter your email and password.")

                else:

                    try:
                        response = login_user(
                            client,
                            email.strip(),
                            password
                        )

                        if response.session and response.user:

                            st.session_state.auth_user = response.user
                            st.session_state.auth_session = response.session

                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error("Login failed. Please try again.")

                    except Exception as e:
                        st.error(f"Login failed: {e}")

    # ======================================
    # SIGNUP
    # ======================================

    with signup_tab:

        st.subheader("Create Your Account")

        with st.form("signup_form"):

            full_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name"
            )

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Create Password",
                type="password",
                placeholder="Minimum 6 characters"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password"
            )

            signup_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if signup_button:

                if not full_name.strip() or not email.strip():
                    st.warning("Please complete all fields.")

                elif len(password) < 6:
                    st.warning("Password must contain at least 6 characters.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                else:

                    try:
                        response = register_user(
                            client,
                            full_name.strip(),
                            email.strip(),
                            password
                        )

                        if response.session and response.user:

                            st.session_state.auth_user = response.user
                            st.session_state.auth_session = response.session

                            st.success("Account created successfully!")
                            st.rerun()

                        else:
                            st.success(
                                "Registration submitted! "
                                "Please verify your email before logging in."
                            )

                    except Exception as e:
                        st.error(f"Registration failed: {e}")

    # ======================================
    # FOOTER
    # ======================================

    st.markdown("""
        <div class="auth-footer">
            Secure authentication powered by Supabase
            <br>
            © 2026 TaskPilot AI
        </div>
    """, unsafe_allow_html=True)

    return False, client, None


# ==========================================
# LOGOUT
# ==========================================

def handle_logout():

    client = st.session_state.get("auth_client")

    try:
        if client:
            logout_user(client)

    except Exception as e:
        st.warning(f"Logout request encountered an issue: {e}")

    finally:

        for key in [
            "auth_user",
            "auth_session",
            "auth_client"
        ]:
            st.session_state.pop(key, None)

        st.rerun()
