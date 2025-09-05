import streamlit as st
import hashlib
import json
import os
from datetime import datetime
from typing import Dict, Optional, Tuple

class AuthManager:
    """Handle user authentication with static data"""
    
    def __init__(self, users_file="users.json"):
        self.users_file = users_file
        self.init_user_storage()
    
    def init_user_storage(self):
        """Initialize user storage file with default admin user"""
        if not os.path.exists(self.users_file):
            # Create default admin user
            default_users = {
                "admin": {
                    "password": self.hash_password("admin123"),
                    "email": "admin@housepredictor.com",
                    "full_name": "System Administrator",
                    "created_date": datetime.now().isoformat(),
                    "last_login": None,
                    "role": "admin",
                    "predictions_count": 0
                },
                "demo": {
                    "password": self.hash_password("demo123"),
                    "email": "demo@housepredictor.com", 
                    "full_name": "Demo User",
                    "created_date": datetime.now().isoformat(),
                    "last_login": None,
                    "role": "user",
                    "predictions_count": 0
                }
            }
            self.save_users(default_users)
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_users(self) -> Dict:
        """Load users from JSON file"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_users(self, users: Dict):
        """Save users to JSON file"""
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=2)
    
    def create_user(self, username: str, password: str, email: str, full_name: str) -> Tuple[bool, str]:
        """Create a new user account"""
        users = self.load_users()
        
        # Check if username already exists
        if username in users:
            return False, "Username already exists"
        
        # Check if email already exists
        for user_data in users.values():
            if user_data.get("email") == email:
                return False, "Email already registered"
        
        # Validate inputs
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters long"
        
        if "@" not in email or "." not in email:
            return False, "Please enter a valid email address"
        
        # Create new user
        users[username] = {
            "password": self.hash_password(password),
            "email": email,
            "full_name": full_name,
            "created_date": datetime.now().isoformat(),
            "last_login": None,
            "role": "user",
            "predictions_count": 0
        }
        
        self.save_users(users)
        return True, "Account created successfully"
    
    def authenticate_user(self, username: str, password: str) -> Tuple[bool, Optional[Dict], str]:
        """Authenticate user credentials"""
        users = self.load_users()
        
        if username not in users:
            return False, None, "Invalid username or password"
        
        user_data = users[username]
        hashed_password = self.hash_password(password)
        
        if user_data["password"] != hashed_password:
            return False, None, "Invalid username or password"
        
        # Update last login
        user_data["last_login"] = datetime.now().isoformat()
        users[username] = user_data
        self.save_users(users)
        
        return True, user_data, "Login successful"
    
    def get_user_info(self, username: str) -> Optional[Dict]:
        """Get user information"""
        users = self.load_users()
        return users.get(username)
    
    def update_prediction_count(self, username: str):
        """Update user's prediction count"""
        users = self.load_users()
        if username in users:
            users[username]["predictions_count"] += 1
            self.save_users(users)

def init_session_state():
    """Initialize session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_data' not in st.session_state:
        st.session_state.user_data = None
    if 'show_signup' not in st.session_state:
        st.session_state.show_signup = False

def show_login_page():
    """Display login page"""
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; margin-bottom: 2rem;">
        <h1 style="color: white; margin: 0;">🏠 House Price Predictor</h1>
        <p style="color: white; font-size: 1.2rem; margin: 0.5rem 0;">AI-Powered Real Estate Valuation</p>
    </div>
    """, unsafe_allow_html=True)
    
    auth_manager = AuthManager()
    
    # Login/Signup toggle
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
        
        with tab1:
            show_login_form(auth_manager)
        
        with tab2:
            show_signup_form(auth_manager)
    
    # Demo credentials info
    st.markdown("---")
    with st.expander("🎮 Demo Credentials"):
        col1, col2 = st.columns(2)
        with col1:
            st.info("**Admin Account:**\n- Username: `admin`\n- Password: `admin123`")
        with col2:
            st.info("**Demo Account:**\n- Username: `demo`\n- Password: `demo123`")

def show_login_form(auth_manager: AuthManager):
    """Display login form"""
    st.subheader("Welcome Back! 👋")
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        col1, col2 = st.columns(2)
        with col1:
            login_button = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
        with col2:
            forgot_button = st.form_submit_button("❓ Forgot Password?", use_container_width=True)
        
        if login_button:
            if username and password:
                success, user_data, message = auth_manager.authenticate_user(username, password)
                
                if success:
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.user_data = user_data
                    st.success(f"✅ {message}")
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
            else:
                st.warning("⚠️ Please enter both username and password")
        
        if forgot_button:
            st.info("📧 Contact admin@housepredictor.com for password reset")

def show_signup_form(auth_manager: AuthManager):
    """Display signup form"""
    st.subheader("Create New Account 🆕")
    
    with st.form("signup_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Full Name", placeholder="Enter your full name")
            username = st.text_input("Username", placeholder="Choose a username")
        
        with col2:
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Create a password")
        
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        
        agree_terms = st.checkbox("I agree to the Terms & Conditions and Privacy Policy")
        
        signup_button = st.form_submit_button("🎉 Create Account", use_container_width=True, type="primary")
        
        if signup_button:
            if not all([full_name, username, email, password, confirm_password]):
                st.error("❌ Please fill in all fields")
            elif password != confirm_password:
                st.error("❌ Passwords do not match")
            elif not agree_terms:
                st.error("❌ Please agree to the terms and conditions")
            else:
                success, message = auth_manager.create_user(username, password, email, full_name)
                
                if success:
                    st.success(f"✅ {message}")
                    st.info("🎯 You can now login with your credentials!")
                    st.balloons()
                else:
                    st.error(f"❌ {message}")

def show_user_profile():
    """Display user profile in sidebar"""
    if st.session_state.authenticated and st.session_state.user_data:
        user_data = st.session_state.user_data
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 👤 User Profile")
        
        # User info card
        st.sidebar.markdown(f"""
        <div style="background-color: #f0f2f6; padding: 1rem; border-radius: 10px; margin-bottom: 1rem;">
            <h4 style="margin: 0; color: #1f77b4;">👋 {user_data['full_name']}</h4>
            <p style="margin: 0.2rem 0; color: #666;">@{st.session_state.username}</p>
            <p style="margin: 0.2rem 0; color: #666;">📧 {user_data['email']}</p>
            <p style="margin: 0.2rem 0; color: #666;">🏷️ {user_data['role'].title()}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # User stats
        col1, col2 = st.sidebar.columns(2)
        with col1:
            st.metric("🎯 Predictions", user_data.get('predictions_count', 0))
        with col2:
            if user_data.get('last_login'):
                last_login = datetime.fromisoformat(user_data['last_login'])
                st.metric("🕒 Last Login", last_login.strftime("%m/%d"))
        
        # Logout button
        if st.sidebar.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.username = None
            st.session_state.user_data = None
            st.rerun()

def require_auth(func):
    """Decorator to require authentication"""
    def wrapper(*args, **kwargs):
        if not st.session_state.get('authenticated', False):
            show_login_page()
            return
        return func(*args, **kwargs)
    return wrapper

def update_user_activity():
    """Update user activity after making a prediction"""
    if st.session_state.authenticated and st.session_state.username:
        auth_manager = AuthManager()
        auth_manager.update_prediction_count(st.session_state.username)
        # Refresh user data in session
        st.session_state.user_data = auth_manager.get_user_info(st.session_state.username)
