import pandas as pd
import numpy as np
import joblib
import logging
from typing import Dict, Any, Tuple, Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HousePricePredictor:
    """House price prediction utility class"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.location_encoder = None
        self.condition_encoder = None
        self.feature_columns = None
        self.is_loaded = False
        
    def load_model(self) -> bool:
        """Load the trained model and preprocessing objects"""
        try:
            self.model = joblib.load('house_price_model.pkl')
            self.scaler = joblib.load('scaler.pkl')
            self.location_encoder = joblib.load('location_encoder.pkl')
            self.condition_encoder = joblib.load('condition_encoder.pkl')
            self.feature_columns = joblib.load('feature_columns.pkl')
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
    
    def get_available_conditions(self) -> list:
        """Get list of available conditions"""
        if not self.is_loaded:
            return []
        return list(self.condition_encoder.classes_)
    
    def validate_input(self, input_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate user input data"""
        try:
            # Check required fields
            required_fields = ['area', 'location', 'bedrooms', 'bathrooms', 
                             'year_built', 'garage', 'garden', 'condition']
            
            for field in required_fields:
                if field not in input_data:
                    return False, f"Missing required field: {field}"
            
            # Validate area
            area = float(input_data['area'])
            if area < 100 or area > 20000:
                return False, "Area must be between 100 and 20,000 square feet"
            
            # Validate bedrooms
            bedrooms = int(input_data['bedrooms'])
            if bedrooms < 1 or bedrooms > 10:
                return False, "Number of bedrooms must be between 1 and 10"
            
            # Validate bathrooms
            bathrooms = float(input_data['bathrooms'])
            if bathrooms < 1 or bathrooms > 10:
                return False, "Number of bathrooms must be between 1 and 10"
            
            # Validate year built
            year_built = int(input_data['year_built'])
            if year_built < 1800 or year_built > 2024:
                return False, "Year built must be between 1800 and 2024"
            
            # Validate garage
            garage = int(input_data['garage'])
            if garage < 0 or garage > 5:
                return False, "Number of garage spaces must be between 0 and 5"
            
            # Validate location
            if input_data['location'] not in self.get_available_locations():
                return False, f"Invalid location. Available locations: {', '.join(self.get_available_locations())}"
            
            # Validate condition
            if input_data['condition'] not in self.get_available_conditions():
                return False, f"Invalid condition. Available conditions: {', '.join(self.get_available_conditions())}"
            
            return True, "Input validation successful"
            
        except ValueError as e:
            return False, f"Invalid data type: {e}"
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def preprocess_input(self, input_data: Dict[str, Any]) -> np.ndarray:
        """Preprocess input data for prediction"""
        try:
            # Create age feature
            age = 2024 - int(input_data['year_built'])
            
            # Encode categorical variables
            location_encoded = self.location_encoder.transform([input_data['location']])[0]
            condition_encoded = self.condition_encoder.transform([input_data['condition']])[0]
            
            # Create feature array in the same order as training
            features = np.array([
                float(input_data['area']),
                location_encoded,
                int(input_data['bedrooms']),
                float(input_data['bathrooms']),
                age,
                int(input_data['garage']),
                int(input_data['garden']),
                condition_encoded
            ]).reshape(1, -1)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            return features_scaled
            
        except Exception as e:
            logger.error(f"Error preprocessing input: {e}")
            raise
    
    def predict_price(self, input_data: Dict[str, Any]) -> Tuple[Optional[float], str]:
        """Predict house price based on input features"""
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
        
        feature_names = ['Area', 'Location', 'Bedrooms', 'Bathrooms', 
                        'Age', 'Garage', 'Garden', 'Condition']
        
        importance_dict = dict(zip(feature_names, self.model.feature_importances_))
        
        # Sort by importance
        return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))

def format_price(price: float) -> str:
    """Format price with proper currency formatting"""
    return f"${price:,.0f}"

def calculate_price_per_sqft(price: float, area: float) -> float:
    """Calculate price per square foot"""
    return price / area if area > 0 else 0

def get_price_category(price: float) -> str:
    """Categorize price into ranges"""
    if price < 100000:
        return "Budget"
    elif price < 300000:
        return "Affordable"
    elif price < 500000:
        return "Mid-range"
    elif price < 1000000:
        return "Premium"
    else:
        return "Luxury"
