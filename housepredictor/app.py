import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from utils import HousePricePredictor, format_price, calculate_price_per_sqft, get_price_category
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

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        background-color: #f0f8ff;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #ffe6e6;
        padding: 1rem;
        border-radius: 5px;
        border-left: 5px solid #ff4444;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #e6f3ff;
        padding: 1rem;
        border-radius: 5px;
        border-left: 5px solid #0066cc;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'predictor' not in st.session_state:
    st.session_state.predictor = HousePricePredictor()
    st.session_state.model_loaded = False
    st.session_state.predictions_history = []

def load_model():
    """Load the machine learning model"""
    with st.spinner("Loading machine learning model..."):
        success = st.session_state.predictor.load_model()
        if success:
            st.session_state.model_loaded = True
            st.success("✅ Model loaded successfully!")
        else:
            st.error("❌ Failed to load model. Please train the model first by running the training script.")
            st.info("Run `python scripts/train_model.py` to train the model.")
        return success

def create_input_form():
    """Create the input form for house features"""
    st.subheader("🏠 Enter House Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        area = st.number_input(
            "Area (Square Feet)",
            min_value=100,
            max_value=20000,
            value=2000,
            step=50,
            help="Total living area in square feet"
        )
        
        bedrooms = st.selectbox(
            "Number of Bedrooms",
            options=[1, 2, 3, 4, 5, 6, 7, 8],
            index=2,
            help="Total number of bedrooms"
        )
        
        bathrooms = st.selectbox(
            "Number of Bathrooms",
            options=[1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5],
            index=2,
            help="Total number of bathrooms"
        )
        
        year_built = st.slider(
            "Year Built",
            min_value=1800,
            max_value=2024,
            value=2000,
            help="Year the house was built"
        )
    
    with col2:
        if st.session_state.model_loaded:
            available_locations = st.session_state.predictor.get_available_locations()
            available_conditions = st.session_state.predictor.get_available_conditions()
        else:
            available_locations = ['Downtown', 'Suburbs', 'Waterfront', 'Hills', 'Industrial', 'University', 'Historic']
            available_conditions = ['Poor', 'Fair', 'Good', 'Excellent']
        
        location = st.selectbox(
            "Location",
            options=available_locations,
            index=1,
            help="Neighborhood or area of the house"
        )
        
        condition = st.selectbox(
            "Condition",
            options=available_conditions,
            index=2,
            help="Overall condition of the house"
        )
        
        garage = st.selectbox(
            "Garage Spaces",
            options=[0, 1, 2, 3, 4, 5],
            index=2,
            help="Number of garage parking spaces"
        )
        
        garden = st.checkbox(
            "Has Garden",
            value=True,
            help="Whether the property has a garden"
        )
    
    return {
        'area': area,
        'location': location,
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'year_built': year_built,
        'garage': garage,
        'garden': int(garden),
        'condition': condition
    }

def display_prediction_results(prediction, input_data):
    """Display prediction results with additional insights"""
    st.subheader("🎯 Price Prediction Results")
    
    # Main prediction display
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"""
        <div class="prediction-box">
            <h2 style="color: #1f77b4; margin: 0;">Estimated Price</h2>
            <h1 style="color: #2e8b57; margin: 10px 0;">{format_price(prediction)}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        price_per_sqft = calculate_price_per_sqft(prediction, input_data['area'])
        st.metric(
            "Price per Sq Ft",
            f"${price_per_sqft:.0f}",
            help="Price per square foot"
        )
    
    with col3:
        category = get_price_category(prediction)
        st.metric(
            "Price Category",
            category,
            help="Price range category"
        )
    
    # Additional insights
    st.subheader("📊 Property Insights")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        age = 2024 - input_data['year_built']
        st.metric("Property Age", f"{age} years")
    
    with col2:
        total_rooms = input_data['bedrooms'] + input_data['bathrooms']
        st.metric("Total Rooms", f"{total_rooms}")
    
    with col3:
        st.metric("Location", input_data['location'])
    
    with col4:
        st.metric("Condition", input_data['condition'])

def display_feature_importance():
    """Display feature importance chart"""
    if not st.session_state.model_loaded:
        return
    
    importance = st.session_state.predictor.get_feature_importance()
    if not importance:
        return
    
    st.subheader("📈 Feature Importance")
    
    # Create feature importance chart
    features = list(importance.keys())
    values = list(importance.values())
    
    fig = px.bar(
        x=values,
        y=features,
        orientation='h',
        title="Feature Importance in Price Prediction",
        labels={'x': 'Importance Score', 'y': 'Features'},
        color=values,
        color_continuous_scale='viridis'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        yaxis={'categoryorder': 'total ascending'}
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_price_comparison_chart(input_data, prediction):
    """Create a comparison chart showing how different features affect price"""
    if not st.session_state.model_loaded:
        return
    
    st.subheader("🔍 Price Sensitivity Analysis")
    
    # Create variations of the input data
    variations = []
    base_data = input_data.copy()
    
    # Area variations
    for area_mult in [0.8, 0.9, 1.0, 1.1, 1.2]:
        data = base_data.copy()
        data['area'] = int(base_data['area'] * area_mult)
        pred, _ = st.session_state.predictor.predict_price(data)
        if pred:
            variations.append({
                'Feature': 'Area',
                'Value': f"{data['area']} sq ft",
                'Price': pred,
                'Change': area_mult
            })
    
    # Bedroom variations
    for bedrooms in range(max(1, base_data['bedrooms'] - 1), min(6, base_data['bedrooms'] + 2)):
        data = base_data.copy()
        data['bedrooms'] = bedrooms
        pred, _ = st.session_state.predictor.predict_price(data)
        if pred:
            variations.append({
                'Feature': 'Bedrooms',
                'Value': f"{bedrooms} bedrooms",
                'Price': pred,
                'Change': bedrooms / base_data['bedrooms']
            })
    
    if variations:
        df_variations = pd.DataFrame(variations)
        
        # Create subplot for different features
        features = df_variations['Feature'].unique()
        
        for feature in features:
            feature_data = df_variations[df_variations['Feature'] == feature]
            
            fig = px.line(
                feature_data,
                x='Value',
                y='Price',
                title=f"Price Sensitivity to {feature}",
                markers=True
            )
            
            # Add current prediction point
            current_idx = feature_data['Change'].sub(1).abs().idxmin()
            current_point = feature_data.loc[current_idx]
            
            fig.add_scatter(
                x=[current_point['Value']],
                y=[current_point['Price']],
                mode='markers',
                marker=dict(size=15, color='red'),
                name='Current Selection'
            )
            
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

def export_predictions():
    """Export prediction history to CSV"""
    if not st.session_state.predictions_history:
        st.warning("No predictions to export.")
        return
    
    df = pd.DataFrame(st.session_state.predictions_history)
    csv = df.to_csv(index=False)
    
    st.download_button(
        label="📥 Download Predictions CSV",
        data=csv,
        file_name=f"house_price_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

def main():
    """Main application function"""
    # Header
    st.markdown('<h1 class="main-header">🏠 House Price Predictor</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
        <strong>Welcome to the House Price Predictor!</strong><br>
        This application uses machine learning to predict house prices based on various features.
        Enter the details of your property below to get an estimated price.
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🛠️ Controls")
        
        # Model loading
        if not st.session_state.model_loaded:
            if st.button("🔄 Load Model", type="primary"):
                load_model()
        else:
            st.success("✅ Model Ready")
            
            # Model info
            with st.expander("ℹ️ Model Information"):
                st.write("**Model Type:** Random Forest Regressor")
                st.write("**Features:** 8 input features")
                st.write("**Training Data:** 5,000 synthetic samples")
        
        st.divider()
        
        # Export functionality
        st.header("📊 Export Data")
        export_predictions()
        
        st.divider()
        
        # About section
        with st.expander("ℹ️ About"):
            st.write("""
            This house price prediction app uses a Random Forest machine learning model
            trained on synthetic housing data. The model considers factors like:
            
            - Property area and location
            - Number of bedrooms and bathrooms
            - Age and condition of the property
            - Additional features (garage, garden)
            
            **Note:** Predictions are estimates based on the training data and should
            not be used as the sole basis for real estate decisions.
            """)
    
    # Main content
    if not st.session_state.model_loaded:
        st.warning("⚠️ Please load the model first using the sidebar button.")
        st.info("If you haven't trained the model yet, run `python scripts/train_model.py` first.")
        return
    
    # Input form
    input_data = create_input_form()
    
    # Prediction button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        predict_button = st.button("🎯 Predict Price", type="primary", use_container_width=True)
    
    if predict_button:
        with st.spinner("Calculating price prediction..."):
            prediction, message = st.session_state.predictor.predict_price(input_data)
            
            if prediction is not None:
                # Display results
                display_prediction_results(prediction, input_data)
                
                # Add to history
                history_entry = input_data.copy()
                history_entry['predicted_price'] = prediction
                history_entry['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.predictions_history.append(history_entry)
                
                # Additional analysis
                col1, col2 = st.columns(2)
                
                with col1:
                    display_feature_importance()
                
                with col2:
                    create_price_comparison_chart(input_data, prediction)
                
            else:
                st.markdown(f"""
                <div class="error-box">
                    <strong>❌ Prediction Error:</strong><br>
                    {message}
                </div>
                """, unsafe_allow_html=True)
    
    # Prediction history
    if st.session_state.predictions_history:
        st.subheader("📋 Recent Predictions")
        
        # Show last 5 predictions
        recent_predictions = st.session_state.predictions_history[-5:]
        
        for i, pred in enumerate(reversed(recent_predictions)):
            with st.expander(f"Prediction {len(recent_predictions) - i}: {format_price(pred['predicted_price'])} - {pred['timestamp']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Area:** {pred['area']} sq ft")
                    st.write(f"**Location:** {pred['location']}")
                    st.write(f"**Bedrooms:** {pred['bedrooms']}")
                    st.write(f"**Bathrooms:** {pred['bathrooms']}")
                
                with col2:
                    st.write(f"**Year Built:** {pred['year_built']}")
                    st.write(f"**Condition:** {pred['condition']}")
                    st.write(f"**Garage:** {pred['garage']} spaces")
                    st.write(f"**Garden:** {'Yes' if pred['garden'] else 'No'}")

if __name__ == "__main__":
    main()
