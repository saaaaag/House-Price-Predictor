import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_rajkot_housing_data(n_samples=3000):
    """Generate synthetic housing market data"""
    np.random.seed(42)
    
    # Rajkot specific locations with price multipliers (in INR per sq ft)
    rajkot_locations = [
        'Kalawad Road', 'University Road', 'Gondal Road', 'Morbi Road', 
        'Rajkot-Ahmedabad Highway', 'Mavdi', 'Kotecha Chowk', 'Raiya Road',
        'Bhaktinagar', 'Kuvadva Road', 'Nana Mava Road', 'Yagnik Road',
        'Kalavad Road', 'Sadhuvasvani Road', 'Patel Colony', 'Jamnagar Road'
    ]
    
    # Price multipliers for different areas (base price per sq ft in INR)
    location_base_prices = {
        'Kalawad Road': 3500, 'University Road': 4200, 'Gondal Road': 3200,
        'Morbi Road': 2800, 'Rajkot-Ahmedabad Highway': 3800, 'Mavdi': 2500,
        'Kotecha Chowk': 4500, 'Raiya Road': 3600, 'Bhaktinagar': 3000,
        'Kuvadva Road': 2700, 'Nana Mava Road': 3300, 'Yagnik Road': 4000,
        'Kalavad Road': 3400, 'Sadhuvasvani Road': 3700, 'Patel Colony': 3100,
        'Jamnagar Road': 2900
    }
    
    # Common amenities in Rajkot
    amenities_list = [
        'Parking', 'Security', 'Lift', 'Garden', 'Gym', 'Swimming Pool',
        'Club House', 'Power Backup', 'Water Supply', 'Gated Community'
    ]
    
    data = []
    
    for i in range(n_samples):
        # Location selection
        location = np.random.choice(rajkot_locations)
        base_price_per_sqft = location_base_prices[location]
        
        # House size (more realistic for Rajkot market)
        house_size = np.random.normal(1200, 400)
        house_size = max(400, min(house_size, 4000))  # 400-4000 sq ft
        house_size = round(house_size)
        
        # Bedrooms and bathrooms
        if house_size < 600:
            bedrooms = np.random.choice([1, 2], p=[0.3, 0.7])
            bathrooms = np.random.choice([1, 2], p=[0.6, 0.4])
        elif house_size < 1000:
            bedrooms = np.random.choice([2, 3], p=[0.4, 0.6])
            bathrooms = np.random.choice([1, 2], p=[0.3, 0.7])
        elif house_size < 1500:
            bedrooms = np.random.choice([2, 3, 4], p=[0.2, 0.6, 0.2])
            bathrooms = np.random.choice([2, 3], p=[0.7, 0.3])
        else:
            bedrooms = np.random.choice([3, 4, 5], p=[0.3, 0.5, 0.2])
            bathrooms = np.random.choice([2, 3, 4], p=[0.4, 0.5, 0.1])
        
        # Age of property (years)
        age = np.random.randint(0, 25)  # 0-25 years old
        
        # Amenities (random selection)
        num_amenities = np.random.randint(2, 8)
        selected_amenities = np.random.choice(amenities_list, num_amenities, replace=False)
        amenities = ', '.join(selected_amenities)
        
        # Calculate price based on various factors
        # Base price calculation
        base_price = house_size * base_price_per_sqft
        
        # Adjustments based on features
        # Age factor (newer properties are more expensive)
        age_factor = 1.0 - (age * 0.02)  # 2% depreciation per year
        age_factor = max(0.6, age_factor)  # Minimum 60% of original value
        
        # Bedroom/bathroom premium
        room_premium = (bedrooms * 50000) + (bathrooms * 30000)
        
        # Amenities premium
        amenity_premium = len(selected_amenities) * 25000
        
        # Final price calculation
        final_price = (base_price * age_factor) + room_premium + amenity_premium
        
        # Add some market noise
        noise_factor = np.random.normal(1.0, 0.15)  # ±15% variation
        final_price *= noise_factor
        
        # Ensure minimum price
        final_price = max(500000, final_price)  # Minimum 5 lakh INR
        
        data.append({
            'location': location,
            'house_size': house_size,
            'bedrooms': bedrooms,
            'bathrooms': bathrooms,
            'amenities': amenities,
            'age': age,
            'price': round(final_price)
        })
    
    return pd.DataFrame(data)

def preprocess_rajkot_data(df):
    """Preprocess housing data for training"""
    logger.info("Preprocessing housing data...")
    
    df_processed = df.copy()
    
    # Encode location
    le_location = LabelEncoder()
    df_processed['location_encoded'] = le_location.fit_transform(df_processed['location'])
    
    # Create amenities count feature
    df_processed['amenities_count'] = df_processed['amenities'].apply(lambda x: len(x.split(', ')))
    
    # Create price per sq ft feature for analysis
    df_processed['price_per_sqft'] = df_processed['price'] / df_processed['house_size']
    
    # Select features for training
    feature_columns = ['house_size', 'location_encoded', 'bedrooms', 'bathrooms', 'age', 'amenities_count']
    
    X = df_processed[feature_columns]
    y = df_processed['price']
    
    return X, y, le_location, feature_columns

def train_rajkot_model(X, y):
    """Train Random Forest model for housing data"""
    logger.info("Training housing price model...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest
    rf_model = RandomForestRegressor(
        n_estimators=150,
        max_depth=25,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    rf_model.fit(X_train_scaled, y_train)
    
    # Predictions and metrics
    y_pred = rf_model.predict(X_test_scaled)
    
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    logger.info(f"Model Performance:")
    logger.info(f"RMSE: ₹{rmse:,.0f}")
    logger.info(f"MAE: ₹{mae:,.0f}")
    logger.info(f"R² Score: {r2:.4f}")
    
    return rf_model, scaler, rmse, mae, r2, X_test, y_test, y_pred

def save_rajkot_model(model, scaler, le_location, feature_columns):
    """Save model and preprocessing objects"""
    logger.info("Saving model...")
    
    joblib.dump(model, 'rajkot_house_model.pkl')
    joblib.dump(scaler, 'rajkot_scaler.pkl')
    joblib.dump(le_location, 'rajkot_location_encoder.pkl')
    joblib.dump(feature_columns, 'rajkot_feature_columns.pkl')
    
    logger.info("Model saved successfully!")

def create_rajkot_visualizations(df, X_test, y_test, y_pred):
    """Create visualizations for housing data"""
    logger.info("Creating market visualizations...")
    
    plt.style.use('default')
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Price vs House Size
    axes[0, 0].scatter(df['house_size'], df['price']/100000, alpha=0.6, color='blue')
    axes[0, 0].set_xlabel('House Size (sq ft)')
    axes[0, 0].set_ylabel('Price (Lakhs INR)')
    axes[0, 0].set_title('House Price vs Size')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Average price by location
    location_prices = df.groupby('location')['price'].mean().sort_values(ascending=False)
    axes[0, 1].barh(range(len(location_prices)), location_prices.values/100000, color='green')
    axes[0, 1].set_xlabel('Average Price (Lakhs INR)')
    axes[0, 1].set_ylabel('Location')
    axes[0, 1].set_title('Average Price by Locations')
    axes[0, 1].set_yticks(range(len(location_prices)))
    axes[0, 1].set_yticklabels(location_prices.index, fontsize=8)
    
    # 3. Actual vs Predicted
    axes[1, 0].scatter(y_test/100000, y_pred/100000, alpha=0.6, color='red')
    axes[1, 0].plot([y_test.min()/100000, y_test.max()/100000], 
                    [y_test.min()/100000, y_test.max()/100000], 'k--', lw=2)
    axes[1, 0].set_xlabel('Actual Price (Lakhs INR)')
    axes[1, 0].set_ylabel('Predicted Price (Lakhs INR)')
    axes[1, 0].set_title('Model Accuracy: Actual vs Predicted')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Price distribution by bedrooms
    bedroom_prices = df.groupby('bedrooms')['price'].mean()
    axes[1, 1].bar(bedroom_prices.index, bedroom_prices.values/100000, color='orange')
    axes[1, 1].set_xlabel('Number of Bedrooms')
    axes[1, 1].set_ylabel('Average Price (Lakhs INR)')
    axes[1, 1].set_title('Average Price by Bedrooms in Rajkot')
    
    plt.tight_layout()
    plt.savefig('rajkot_market_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    logger.info("Rajkot visualizations saved as 'rajkot_market_analysis.png'")

def main():
    """Main training pipeline for housing model"""
    logger.info("Starting housing price model training...")
    
    try:
        # Generate Rajkot housing data
        logger.info("Generating Rajkot housing market data...")
        df = generate_rajkot_housing_data(3000)
        logger.info(f"Generated {len(df)} Rajkot property samples")
        
        # Save dataset
        df.to_csv('rajkot_housing_dataset.csv', index=False)
        logger.info("Rajkot dataset saved as 'rajkot_housing_dataset.csv'")
        
        # Preprocess data
        X, y, le_location, feature_columns = preprocess_rajkot_data(df)
        
        # Train model
        model, scaler, rmse, mae, r2, X_test, y_test, y_pred = train_rajkot_model(X, y)
        
        # Save model
        save_rajkot_model(model, scaler, le_location, feature_columns)
        
        # Create visualizations
        create_rajkot_visualizations(df, X_test, y_test, y_pred)
        
        # Print summary
        print("\n" + "="*60)
        print("HOUSING MODEL TRAINING COMPLETED!")
        print("="*60)
        print(f"Dataset: {len(df)} properties")
        print(f"RMSE: ₹{rmse:,.0f}")
        print(f"MAE: ₹{mae:,.0f}")
        print(f"R² Score: {r2:.4f}")
        print(f"Average Price: ₹{df['price'].mean():,.0f}")
        print(f"Price Range: ₹{df['price'].min():,.0f} - ₹{df['price'].max():,.0f}")
        print("\nFiles created:")
        print("- rajkot_house_model.pkl")
        print("- rajkot_scaler.pkl") 
        print("- rajkot_location_encoder.pkl")
        print("- rajkot_feature_columns.pkl")
        print("- rajkot_housing_dataset.csv")
        print("- rajkot_market_analysis.png")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Error during model training: {str(e)}")
        raise

if __name__ == "__main__":
    main()
