import pandas as pd
import numpy as np
import joblib
import logging
from typing import Dict, Any, Tuple, Optional
from broker_manager import BrokerManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RajkotHousePricePredictor:
    """House price prediction utility class"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.location_encoder = None
        self.feature_columns = None
        self.is_loaded = False
        self.broker_manager = BrokerManager()
        
    def load_model(self) -> bool:
        """Load the trained model and preprocessing objects"""
        try:
            self.model = joblib.load('rajkot_house_model.pkl')
            self.scaler = joblib.load('rajkot_scaler.pkl')
            self.location_encoder = joblib.load('rajkot_location_encoder.pkl')
            self.feature_columns = joblib.load('rajkot_feature_columns.pkl')
            self.is_loaded = True
            logger.info("Model loaded successfully!")
            return True
        except FileNotFoundError as e:
            logger.error(f"Model files not found: {e}")
            return False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def get_available_locations(self) -> list:
        """Get list of available locations"""
        if not self.is_loaded:
            return []
        return list(self.location_encoder.classes_)
    
    def get_rajkot_amenities(self) -> list:
        """Get common amenities"""
        return [
            'Parking', 'Security', 'Lift', 'Garden', 'Gym', 'Swimming Pool',
            'Club House', 'Power Backup', 'Water Supply', 'Gated Community'
        ]
    
    def validate_input(self, input_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate user input data for properties"""
        try:
            # Check required fields
            required_fields = ['location', 'house_size', 'bedrooms', 'bathrooms', 'age', 'amenities']
            
            for field in required_fields:
                if field not in input_data:
                    return False, f"Missing required field: {field}"
            
            # Validate house size
            house_size = float(input_data['house_size'])
            if house_size < 200 or house_size > 10000:
                return False, "House size must be between 200 and 10,000 square feet"
            
            # Validate bedrooms
            bedrooms = int(input_data['bedrooms'])
            if bedrooms < 1 or bedrooms > 8:
                return False, "Number of bedrooms must be between 1 and 8"
            
            # Validate bathrooms
            bathrooms = int(input_data['bathrooms'])
            if bathrooms < 1 or bathrooms > 6:
                return False, "Number of bathrooms must be between 1 and 6"
            
            # Validate age
            age = int(input_data['age'])
            if age < 0 or age > 50:
                return False, "Property age must be between 0 and 50 years"
            
            # Validate location
            if input_data['location'] not in self.get_available_locations():
                return False, f"Invalid location. Available locations: {', '.join(self.get_available_locations())}"
            
            return True, "Input validation successful"
            
        except ValueError as e:
            return False, f"Invalid data type: {e}"
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def preprocess_input(self, input_data: Dict[str, Any]) -> np.ndarray:
        """Preprocess input data for prediction"""
        try:
            # Encode location
            location_encoded = self.location_encoder.transform([input_data['location']])[0]
            
            # Count amenities
            amenities_count = len(input_data['amenities']) if isinstance(input_data['amenities'], list) else 0
            
            # Create feature array in the same order as training
            features = np.array([
                float(input_data['house_size']),
                location_encoded,
                int(input_data['bedrooms']),
                int(input_data['bathrooms']),
                int(input_data['age']),
                amenities_count
            ]).reshape(1, -1)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            return features_scaled
            
        except Exception as e:
            logger.error(f"Error preprocessing input: {e}")
            raise
    
    def predict_price(self, input_data: Dict[str, Any]) -> Tuple[Optional[float], str]:
        """Predict house price for property"""
        if not self.is_loaded:
            return None, "Model not loaded. Please train the model first."
        
        # Validate input
        is_valid, message = self.validate_input(input_data)
        if not is_valid:
            return None, message
        
        try:
            # Preprocess input
            features = self.preprocess_input(input_data)
            
            # Make prediction
            prediction = self.model.predict(features)[0]
            
            # Ensure prediction is positive
            prediction = max(0, prediction)
            
            return prediction, "Prediction successful"
            
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return None, f"Prediction error: {e}"
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from the trained model"""
        if not self.is_loaded or not hasattr(self.model, 'feature_importances_'):
            return {}
        
        feature_names = ['House Size', 'Location', 'Bedrooms', 'Bathrooms', 'Age', 'Amenities Count']
        
        importance_dict = dict(zip(feature_names, self.model.feature_importances_))
        
        # Sort by importance
        return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
    
    def get_recommended_broker(self, location: str, price: float) -> Optional[Dict]:
        """Get recommended broker for the property"""
        # Determine price range
        if price < 2000000:  # Less than 20 lakhs
            price_range = "budget"
        elif price < 5000000:  # Less than 50 lakhs
            price_range = "mid-range"
        else:
            price_range = "premium"
        
        return self.broker_manager.recommend_broker(location, price_range)

def format_inr_price(price: float) -> str:
    """Format price in Indian Rupees with proper formatting"""
    if price >= 10000000:  # 1 crore or more
        return f"₹{price/10000000:.2f} Cr"
    elif price >= 100000:  # 1 lakh or more
        return f"₹{price/100000:.2f} L"
    else:
        return f"₹{price:,.0f}"

def calculate_price_per_sqft_inr(price: float, area: float) -> float:
    """Calculate price per square foot in INR"""
    return price / area if area > 0 else 0

def get_rajkot_price_category(price: float) -> str:
    """Categorize price into market ranges"""
    if price < 1500000:  # Less than 15 lakhs
        return "Budget"
    elif price < 3000000:  # Less than 30 lakhs
        return "Affordable"
    elif price < 5000000:  # Less than 50 lakhs
        return "Mid-range"
    elif price < 10000000:  # Less than 1 crore
        return "Premium"
    else:
        return "Luxury"

def get_location_insights(location: str) -> Dict[str, str]:
    """Get insights about locations"""
    location_info = {
        'Kalawad Road': {
            'description': 'Prime commercial and residential area with excellent connectivity',
            'highlights': 'Shopping centers, restaurants, good infrastructure'
        },
        'University Road': {
            'description': 'Educational hub with modern amenities and peaceful environment',
            'highlights': 'Near universities, hospitals, well-planned area'
        },
        'Gondal Road': {
            'description': 'Developing area with good investment potential',
            'highlights': 'Affordable housing, growing infrastructure'
        },
        'Kotecha Chowk': {
            'description': 'Central location with premium properties',
            'highlights': 'Business district, luxury housing, central location'
        },
        'Raiya Road': {
            'description': 'Well-connected area with mixed residential and commercial properties',
            'highlights': 'Good connectivity, established neighborhood'
        }
    }
    
    return location_info.get(location, {
        'description': 'Developing area with good potential',
        'highlights': 'Growing infrastructure, residential area'
    })
