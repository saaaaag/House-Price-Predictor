import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from rajkot_utils import (
    RajkotHousePricePredictor, format_inr_price, calculate_price_per_sqft_inr, 
    get_rajkot_price_category, get_location_insights
)
from broker_manager import BrokerManager, display_broker_card, show_add_broker_form
from auth import (
    init_session_state, show_login_page, show_user_profile, 
    require_auth, update_user_activity
)
import logging
from datetime import datetime
import io
import base64

# Configure page
st.set_page_config(
    page_title="House Price Predictor",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Rajkot theme
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #ff6b35;
        text-align: center;
        margin-bottom: 2rem;
    }
    .rajkot-banner {
        background: linear-gradient(135deg, #ff6b35 0%, #f7931e 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        background: linear-gradient(135deg, #fff8f0 0%, #ffe6cc 100%);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #ff6b35;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .broker-recommendation {
        background: linear-gradient(135deg, #e8f5e8 0%, #d4edda 100%);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #28a745;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .location-insight {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        color: #0d47a1;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #2196f3;
        margin: 1rem 0;
    }
    .nav-tab {
        background: #ff6b35;
        color: white;
        border-radius: 10px 10px 0 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
init_session_state()

# Initialize Rajkot predictor in session state
if 'rajkot_predictor' not in st.session_state:
    st.session_state.rajkot_predictor = RajkotHousePricePredictor()
    st.session_state.rajkot_model_loaded = False
    st.session_state.predictions_history = []

def load_rajkot_model():
    """Load the machine learning model"""
    with st.spinner("Loading housing market model..."):
        success = st.session_state.rajkot_predictor.load_model()
        if success:
            st.session_state.rajkot_model_loaded = True
            st.success("✅ Model loaded successfully!")
        else:
            st.error("❌ Failed to load model. Please train the model first.")
            st.info("Run `python scripts/train_rajkot_model.py` to train the model.")
        return success

def create_rajkot_input_form():
    """Create input form for property features"""
    st.subheader("🏠 Enter Property Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Location selection
        if st.session_state.rajkot_model_loaded:
            available_locations = st.session_state.rajkot_predictor.get_available_locations()
        else:
            available_locations = [
                'Kalawad Road', 'University Road', 'Gondal Road', 'Morbi Road',
                'Rajkot-Ahmedabad Highway', 'Mavdi', 'Kotecha Chowk', 'Raiya Road',
                'Bhaktinagar', 'Kuvadva Road', 'Nana Mava Road', 'Yagnik Road'
            ]
        
        location = st.selectbox(
            "📍 Location",
            options=available_locations,
            index=1,
            help="Select the area/locality"
        )
        
        house_size = st.number_input(
            "🏠 House Size (sq.ft.)",
            min_value=200,
            max_value=10000,
            value=1200,
            step=50,
            help="Total built-up area in square feet"
        )
        
        bedrooms = st.selectbox(
            "🛏️ Number of Bedrooms",
            options=[1, 2, 3, 4, 5, 6],
            index=2,
            help="Total number of bedrooms"
        )
        
        bathrooms = st.selectbox(
            "🚿 Number of Bathrooms",
            options=[1, 2, 3, 4, 5, 6],
            index=1,
            help="Total number of bathrooms"
        )
    
    with col2:
        age = st.slider(
            "📅 Property Age (Years)",
            min_value=0,
            max_value=50,
            value=5,
            help="Age of the property in years"
        )
        
        # Amenities selection
        available_amenities = st.session_state.rajkot_predictor.get_rajkot_amenities()
        amenities = st.multiselect(
            "🏢 Amenities",
            options=available_amenities,
            default=['Parking', 'Security', 'Water Supply'],
            help="Select available amenities"
        )
        
        # Additional info
        st.markdown("### 📋 Property Summary")
        st.info(f"""
        **Location:** {location}  
        **Size:** {house_size} sq.ft.  
        **Configuration:** {bedrooms}BHK, {bathrooms} Bath  
        **Age:** {age} years  
        **Amenities:** {len(amenities)} selected
        """)
    
    return {
        'location': location,
        'house_size': house_size,
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'age': age,
        'amenities': amenities
    }

def display_rajkot_prediction_results(prediction, input_data, user_info):
    """Display prediction results"""
    st.subheader("🎯 Property Price Prediction")
    
    # Main prediction display
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"""
        <div class="prediction-box">
            <h2 style="color: #ff6b35; margin: 0;">💰 Estimated Price</h2>
            <h1 style="color: #2e8b57; margin: 10px 0;">{format_inr_price(prediction)}</h1>
            <p style="margin: 0; color: #666;">Prediction {input_data['location']}</p>
            <p style="margin: 0; color: #666;">Generated by {user_info['full_name']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Key metrics
        price_per_sqft = calculate_price_per_sqft_inr(prediction, input_data['house_size'])
        category = get_rajkot_price_category(prediction)
        
        st.metric("Price per Sq Ft", f"₹{price_per_sqft:,.0f}")
        st.metric("Price Category", category)
        st.metric("Total Amenities", len(input_data['amenities']))
    
    # Location insights
    location_info = get_location_insights(input_data['location'])
    st.markdown(f"""
    <div class="location-insight">
        <h4 style="color: #2196f3; margin: 0;">📍 About {input_data['location']}</h4>
        <p style="margin: 0.5rem 0;"><strong>Description:</strong> {location_info['description']}</p>
        <p style="margin: 0;"><strong>Highlights:</strong> {location_info['highlights']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Broker recommendation
    recommended_broker = st.session_state.rajkot_predictor.get_recommended_broker(
        input_data['location'], prediction
    )
    
    if recommended_broker:
        st.markdown(f"""
        <div class="broker-recommendation">
            <h4 style="color: #28a745; margin: 0;">🤝 Recommended Broker</h4>
            <div style="margin-top: 1rem; color: #333;">
                <h5 style="margin: 0;">{recommended_broker['name']}</h5>
                <p style="margin: 0.2rem 0;"><strong>Agency:</strong> {recommended_broker['agency']}</p>
                <p style="margin: 0.2rem 0;"><strong>Experience:</strong> {recommended_broker['experience']} years</p>
                <p style="margin: 0.2rem 0;"><strong>Commission:</strong> {recommended_broker['commission']}%</p>
                <p style="margin: 0.2rem 0;"><strong>Contact:</strong> {recommended_broker['contact']}</p>
                <p style="margin: 0.2rem 0;"><strong>Email:</strong> {recommended_broker['email']}</p>
                <p style="margin: 0.2rem 0;"><strong>Rating:</strong> {'⭐' * int(recommended_broker.get('rating', 4))} ({recommended_broker.get('rating', 4.0)})</p>
                <p style="margin: 0.2rem 0; font-size: 0.9rem; color: #666;">
                    <em>Specializes in {input_data['location']} area</em>
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Property insights
    st.subheader("📊 Property Analysis")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Configuration", f"{input_data['bedrooms']}BHK")
    
    with col2:
        st.metric("Property Age", f"{input_data['age']} years")
    
    with col3:
        total_rooms = input_data['bedrooms'] + input_data['bathrooms']
        st.metric("Total Rooms", f"{total_rooms}")
    
    with col4:
        st.metric("Area", f"{input_data['house_size']} sq.ft.")

def display_rajkot_feature_importance():
    """Display feature importance for model"""
    if not st.session_state.rajkot_model_loaded:
        return
    
    importance = st.session_state.rajkot_predictor.get_feature_importance()
    if not importance:
        return
    
    st.subheader("📈 Key Factors Affecting Property Prices")
    
    # Create feature importance chart
    features = list(importance.keys())
    values = list(importance.values())
    
    fig = px.bar(
        x=values,
        y=features,
        orientation='h',
        title="Feature Importance in Housing Market",
        labels={'x': 'Importance Score', 'y': 'Features'},
        color=values,
        color_continuous_scale='oranges'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        yaxis={'categoryorder': 'total ascending'}
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_brokers_page():
    """Display brokers management page"""
    st.markdown("""
    <div class="rajkot-banner">
        <h1>🤝 Real Estate Brokers</h1>
        <p>Connect with verified brokers specializing properties</p>
    </div>
    """, unsafe_allow_html=True)
    
    broker_manager = BrokerManager()
    
    # Broker statistics
    stats = broker_manager.get_broker_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Brokers", stats['total'])
    with col2:
        st.metric("Avg Experience", f"{stats['avg_experience']} years")
    with col3:
        st.metric("Avg Commission", f"{stats['avg_commission']}%")
    with col4:
        st.metric("Avg Rating", f"{stats['avg_rating']} ⭐")
    
    # Tabs for different broker operations
    tab1, tab2 = st.tabs(["👥 All Brokers", "➕ Add Broker"])
    
    with tab1:
        st.subheader("Available Brokers")
        
        brokers = broker_manager.get_all_brokers()
        
        if not brokers:
            st.warning("No brokers found. Add some brokers to get started.")
        else:
            # Filter options
            col1, col2 = st.columns(2)
            with col1:
                experience_filter = st.slider("Minimum Experience (Years)", 0, 20, 0)
            with col2:
                max_commission = st.slider("Maximum Commission (%)", 0.0, 5.0, 5.0)
            
            # Filter brokers
            filtered_brokers = {
                k: v for k, v in brokers.items() 
                if v.get('experience', 0) >= experience_filter 
                and v.get('commission', 0) <= max_commission
            }
            
            st.write(f"Showing {len(filtered_brokers)} brokers")
            
            # Display broker cards
            for broker_id, broker_data in filtered_brokers.items():
                display_broker_card(broker_id, broker_data)
    
    with tab2:
        show_add_broker_form()

def export_rajkot_predictions():
    """Export prediction history to CSV"""
    if not st.session_state.predictions_history:
        st.warning("No predictions to export.")
        return
    
    df = pd.DataFrame(st.session_state.predictions_history)
    csv = df.to_csv(index=False)
    
    st.download_button(
        label="📥 Download Predictions CSV",
        data=csv,
        file_name=f"rajkot_predictions_{st.session_state.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

@require_auth
def main_rajkot_app():
    """Main application function"""
    user_data = st.session_state.user_data
    
    # Navigation
    st.markdown("""
    <div class="rajkot-banner">
        <h1>House Price Predictor</h1>
        <p>AI-Powered Real Estate Valuation</p>
        <p style="font-size: 1rem; opacity: 0.9;">Welcome back, {user_name}! 🎉</p>
    </div>
    """.format(user_name=user_data['full_name']), unsafe_allow_html=True)
    
    # Show user profile in sidebar
    show_user_profile()
    
    # Main navigation tabs
    tab1, tab2 = st.tabs(["🏠 Price Prediction", "🤝 Brokers"])
    
    with tab1:
        # Sidebar controls
        with st.sidebar:
            st.header("🛠️Model Controls")
            
            # Model loading
            if not st.session_state.rajkot_model_loaded:
                if st.button("🔄 Load Model", type="primary"):
                    load_rajkot_model()
            else:
                st.success("✅ Model Ready")
                
                # Model info
                with st.expander("ℹ️ Model Info"):
                    st.write("**Model Type:** Random Forest Regressor")
                    st.write("**Training Data:** 3,000 Rajkot properties")
                    st.write("**Locations:** 16 Rajkot areas")
                    st.write("**Currency:** Indian Rupees (₹)")
            
            st.divider()
            
            # Export functionality
            st.header("📊 Export Data")
            export_rajkot_predictions()
            
            st.divider()
            
            # User stats
            st.header("📈 Your Stats")
            st.metric("Total Predictions", user_data.get('predictions_count', 0))
            st.metric("Member Since", datetime.fromisoformat(user_data['created_date']).strftime("%B %Y"))
        
        # Main prediction content
        if not st.session_state.rajkot_model_loaded:
            st.warning("⚠️ Please load the model first using the sidebar button.")
            st.info("If you haven't trained the model yet, run `python scripts/train_rajkot_model.py` first.")
            return
        
        # Input form
        input_data = create_rajkot_input_form()
        
        # Prediction button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            predict_button = st.button("🎯 Predict Property Price", type="primary", use_container_width=True)
        
        if predict_button:
            with st.spinner("Calculating property price..."):
                prediction, message = st.session_state.rajkot_predictor.predict_price(input_data)
                
                if prediction is not None:
                    # Display results
                    display_rajkot_prediction_results(prediction, input_data, user_data)
                    
                    # Update user activity
                    update_user_activity()
                    
                    # Add to history
                    history_entry = input_data.copy()
                    history_entry['predicted_price'] = prediction
                    history_entry['predicted_price_formatted'] = format_inr_price(prediction)
                    history_entry['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    history_entry['user'] = st.session_state.username
                    history_entry['location_type'] = 'Rajkot'
                    st.session_state.predictions_history.append(history_entry)
                    
                    # Feature importance
                    display_rajkot_feature_importance()
                    
                    st.success(f"🎉 Prediction completed! Total predictions: {st.session_state.user_data.get('predictions_count', 0) + 1}")
                    
                else:
                    st.error(f"❌ Prediction Error: {message}")
        
        # Prediction history
        if st.session_state.predictions_history:
            st.subheader("📋 Recent Predictions")
            
            # Show last 5 predictions for current user
            user_predictions = [pred for pred in st.session_state.predictions_history 
                              if pred.get('user') == st.session_state.username]
            recent_predictions = user_predictions[-5:]
            
            for i, pred in enumerate(reversed(recent_predictions)):
                with st.expander(f"Prediction {len(recent_predictions) - i}: {pred.get('predicted_price_formatted', format_inr_price(pred['predicted_price']))} - {pred['timestamp']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Location:** {pred['location']}")
                        st.write(f"**Size:** {pred['house_size']} sq.ft.")
                        st.write(f"**Configuration:** {pred['bedrooms']}BHK, {pred['bathrooms']} Bath")
                    
                    with col2:
                        st.write(f"**Age:** {pred['age']} years")
                        st.write(f"**Amenities:** {len(pred.get('amenities', []))} selected")
                        st.write(f"**Price/Sq.Ft:** ₹{calculate_price_per_sqft_inr(pred['predicted_price'], pred['house_size']):,.0f}")
    
    with tab2:
        show_brokers_page()

def main():
    """Main entry point for app"""
    init_session_state()
    
    # Check authentication
    if not st.session_state.authenticated:
        show_login_page()
    else:
        main_rajkot_app()

if __name__ == "__main__":
    main()
