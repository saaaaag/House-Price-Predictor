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

def generate_synthetic_data(n_samples=5000):
    """Generate synthetic house price data for training"""
    np.random.seed(42)
    
    # Define locations with different price multipliers
    locations = ['Downtown', 'Suburbs', 'Waterfront', 'Hills', 'Industrial', 'University', 'Historic']
    location_multipliers = [1.5, 1.0, 2.0, 1.3, 0.7, 1.1, 1.4]
    
    data = []
    
    for i in range(n_samples):
        # Basic features
        area = np.random.normal(2000, 800)
        area = max(500, min(area, 8000))  # Constrain area between 500-8000 sq ft
        
        bedrooms = np.random.choice([1, 2, 3, 4, 5, 6], p=[0.05, 0.15, 0.35, 0.30, 0.12, 0.03])
        bathrooms = np.random.choice([1, 1.5, 2, 2.5, 3, 3.5, 4], p=[0.1, 0.1, 0.3, 0.2, 0.2, 0.05, 0.05])
        
        year_built = np.random.randint(1950, 2024)
        age = 2024 - year_built
        
        # Location
        location_idx = np.random.randint(0, len(locations))
        location = locations[location_idx]
        location_multiplier = location_multipliers[location_idx]
        
        # Additional features
        garage = np.random.choice([0, 1, 2, 3], p=[0.2, 0.4, 0.3, 0.1])
        garden = np.random.choice([0, 1], p=[0.4, 0.6])
        condition = np.random.choice(['Poor', 'Fair', 'Good', 'Excellent'], p=[0.1, 0.2, 0.5, 0.2])
        
        # Calculate base price
        base_price = (
            area * 100 +  # $100 per sq ft base
            bedrooms * 10000 +  # $10k per bedroom
            bathrooms * 8000 +  # $8k per bathroom
            garage * 15000 +  # $15k per garage space
            garden * 20000 +  # $20k for garden
            max(0, (2024 - age) * 500)  # Newer homes worth more
        )
        
        # Apply location multiplier
        base_price *= location_multiplier
        
        # Apply condition multiplier
        condition_multipliers = {'Poor': 0.7, 'Fair': 0.85, 'Good': 1.0, 'Excellent': 1.2}
        base_price *= condition_multipliers[condition]
        
        # Add some noise
        noise = np.random.normal(0, base_price * 0.1)
        final_price = max(50000, base_price + noise)  # Minimum price of $50k
        
        data.append({
            'area': round(area),
            'location': location,
            'bedrooms': bedrooms,
            'bathrooms': bathrooms,
            'year_built': year_built,
            'garage': garage,
            'garden': garden,
            'condition': condition,
            'price': round(final_price)
        })
    
    return pd.DataFrame(data)

def preprocess_data(df):
    """Preprocess the data for training"""
    logger.info("Preprocessing data...")
    
    # Create a copy to avoid modifying original data
    df_processed = df.copy()
    
    # Create age feature
    df_processed['age'] = 2024 - df_processed['year_built']
    
    # Encode categorical variables
    le_location = LabelEncoder()
    le_condition = LabelEncoder()
    
    df_processed['location_encoded'] = le_location.fit_transform(df_processed['location'])
    df_processed['condition_encoded'] = le_condition.fit_transform(df_processed['condition'])
    
    # Select features for training
    feature_columns = ['area', 'location_encoded', 'bedrooms', 'bathrooms', 
                      'age', 'garage', 'garden', 'condition_encoded']
    
    X = df_processed[feature_columns]
    y = df_processed['price']
    
    return X, y, le_location, le_condition, feature_columns

def train_model(X, y):
    """Train the Random Forest model"""
    logger.info("Training Random Forest model...")
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale the features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest model
    rf_model = RandomForestRegressor(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    rf_model.fit(X_train_scaled, y_train)
    
    # Make predictions
    y_pred = rf_model.predict(X_test_scaled)
    
    # Calculate metrics
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    logger.info(f"Model Performance:")
    logger.info(f"RMSE: ${rmse:,.2f}")
    logger.info(f"MAE: ${mae:,.2f}")
    logger.info(f"R² Score: {r2:.4f}")
    
    return rf_model, scaler, rmse, mae, r2, X_test, y_test, y_pred

def save_model_and_encoders(model, scaler, le_location, le_condition, feature_columns):
    """Save the trained model and preprocessing objects"""
    logger.info("Saving model and preprocessing objects...")
    
    # Save model and preprocessing objects
    joblib.dump(model, 'house_price_model.pkl')
    joblib.dump(scaler, 'scaler.pkl')
    joblib.dump(le_location, 'location_encoder.pkl')
    joblib.dump(le_condition, 'condition_encoder.pkl')
    joblib.dump(feature_columns, 'feature_columns.pkl')
    
    logger.info("Model and preprocessing objects saved successfully!")

def create_visualizations(df, X_test, y_test, y_pred):
    """Create and save visualizations"""
    logger.info("Creating visualizations...")
    
    plt.style.use('default')
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Price vs Area scatter plot
    axes[0, 0].scatter(df['area'], df['price'], alpha=0.6, color='blue')
    axes[0, 0].set_xlabel('Area (sq ft)')
    axes[0, 0].set_ylabel('Price ($)')
    axes[0, 0].set_title('House Price vs Area')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Price distribution by location
    location_prices = df.groupby('location')['price'].mean().sort_values(ascending=False)
    axes[0, 1].bar(range(len(location_prices)), location_prices.values, color='green')
    axes[0, 1].set_xlabel('Location')
    axes[0, 1].set_ylabel('Average Price ($)')
    axes[0, 1].set_title('Average Price by Location')
    axes[0, 1].set_xticks(range(len(location_prices)))
    axes[0, 1].set_xticklabels(location_prices.index, rotation=45)
    
    # 3. Actual vs Predicted prices
    axes[1, 0].scatter(y_test, y_pred, alpha=0.6, color='red')
    axes[1, 0].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'k--', lw=2)
    axes[1, 0].set_xlabel('Actual Price ($)')
    axes[1, 0].set_ylabel('Predicted Price ($)')
    axes[1, 0].set_title('Actual vs Predicted Prices')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Price distribution by number of bedrooms
    bedroom_prices = df.groupby('bedrooms')['price'].mean()
    axes[1, 1].bar(bedroom_prices.index, bedroom_prices.values, color='orange')
    axes[1, 1].set_xlabel('Number of Bedrooms')
    axes[1, 1].set_ylabel('Average Price ($)')
    axes[1, 1].set_title('Average Price by Bedrooms')
    
    plt.tight_layout()
    plt.savefig('model_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    logger.info("Visualizations saved as 'model_analysis.png'")

def main():
    """Main training pipeline"""
    logger.info("Starting house price prediction model training...")
    
    try:
        # Generate synthetic data
        logger.info("Generating synthetic housing data...")
        df = generate_synthetic_data(5000)
        logger.info(f"Generated {len(df)} samples")
        
        # Save the dataset
        df.to_csv('housing_dataset.csv', index=False)
        logger.info("Dataset saved as 'housing_dataset.csv'")
        
        # Preprocess data
        X, y, le_location, le_condition, feature_columns = preprocess_data(df)
        
        # Train model
        model, scaler, rmse, mae, r2, X_test, y_test, y_pred = train_model(X, y)
        
        # Save model and encoders
        save_model_and_encoders(model, scaler, le_location, le_condition, feature_columns)
        
        # Create visualizations
        create_visualizations(df, X_test, y_test, y_pred)
        
        # Print summary
        print("\n" + "="*50)
        print("MODEL TRAINING COMPLETED SUCCESSFULLY!")
        print("="*50)
        print(f"Dataset size: {len(df)} samples")
        print(f"RMSE: ${rmse:,.2f}")
        print(f"MAE: ${mae:,.2f}")
        print(f"R² Score: {r2:.4f}")
        print("\nFiles created:")
        print("- house_price_model.pkl")
        print("- scaler.pkl")
        print("- location_encoder.pkl")
        print("- condition_encoder.pkl")
        print("- feature_columns.pkl")
        print("- housing_dataset.csv")
        print("- model_analysis.png")
        print("="*50)
        
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        raise

if __name__ == "__main__":
    main()
