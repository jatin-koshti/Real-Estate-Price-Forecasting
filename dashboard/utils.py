import os
import numpy as np
import pandas as pd
import joblib

def load_data():
    csv_path = 'data/cleaned_house_prices.csv'
    if not os.path.exists(csv_path):
        # Fallback to local paths if running from dashboard subdirectory
        csv_path = '../data/cleaned_house_prices.csv'
        if not os.path.exists(csv_path):
            raise FileNotFoundError("Cleaned dataset not found. Please run scripts first.")
    return pd.read_csv(csv_path)

def load_model():
    model_path = 'models/best_model.joblib'
    if not os.path.exists(model_path):
        model_path = '../models/best_model.joblib'
        if not os.path.exists(model_path):
            raise FileNotFoundError("Trained model pipeline not found. Please run model_train.py first.")
    return joblib.load(model_path)

def load_metrics():
    metrics_path = 'models/model_comparison.csv'
    if not os.path.exists(metrics_path):
        metrics_path = '../models/model_comparison.csv'
        if not os.path.exists(metrics_path):
            return None
    return pd.read_csv(metrics_path)

def load_feature_importances():
    feat_path = 'models/feature_importances.csv'
    if not os.path.exists(feat_path):
        feat_path = '../models/feature_importances.csv'
        if not os.path.exists(feat_path):
            return None
    return pd.read_csv(feat_path)

def get_cities_and_localities(df):
    """Returns a dictionary of city -> list of localities"""
    city_loc_dict = {}
    for city in df['City'].unique():
        city_loc_dict[city] = sorted(df[df['City'] == city]['Locality'].unique().tolist())
    return city_loc_dict

def predict_house_price(inputs):
    """
    Inputs dictionary containing:
    Property_Type, BHK, Bathrooms, Area_SqFt, Floor_Number, Furnishing_Status, 
    City, Locality, Distance_City_Center, Nearby_Schools, Nearby_Hospitals, 
    Nearby_Metro_Station, Property_Age, Parking_Availability, Security_Features
    """
    model = load_model()
    
    # Calculate engineered features dynamically
    # 1. Location Score: 10 * exp(-0.08 * Distance_City_Center)
    dist = float(inputs['Distance_City_Center'])
    loc_score = round(10.0 * np.exp(-0.08 * dist), 2)
    
    # 2. Amenity Score: Parking (2), Security (2), Metro (<2: 2, <5: 1, else 0), Schools (max 2), Hospitals (max 2)
    amenity_score = 0.0
    if inputs['Parking_Availability'] == 'Yes':
        amenity_score += 2.0
    if inputs['Security_Features'] == 'Yes':
        amenity_score += 2.0
        
    metro_dist = float(inputs['Nearby_Metro_Station'])
    if metro_dist < 2.0:
        amenity_score += 2.0
    elif metro_dist < 5.0:
        amenity_score += 1.0
        
    amenity_score += min(2.0, float(inputs['Nearby_Schools']) * 0.5)
    amenity_score += min(2.0, float(inputs['Nearby_Hospitals']) * 0.5)
    amenity_score = round(amenity_score, 2)
    
    # 3. Property Age Group
    age = float(inputs['Property_Age'])
    if age <= 5:
        age_group = 'New'
    elif age <= 15:
        age_group = 'Moderate'
    else:
        age_group = 'Old'
        
    # Build complete features dictionary in the EXACT order expected by the pipeline
    features = {
        'Property_Type': [inputs['Property_Type']],
        'BHK': [int(inputs['BHK'])],
        'Bathrooms': [float(inputs['Bathrooms'])],
        'Area_SqFt': [float(inputs['Area_SqFt'])],
        'Floor_Number': [int(inputs['Floor_Number'])],
        'Furnishing_Status': [inputs['Furnishing_Status']],
        'City': [inputs['City']],
        'Locality': [inputs['Locality']],
        'Distance_City_Center': [dist],
        'Nearby_Schools': [int(inputs['Nearby_Schools'])],
        'Nearby_Hospitals': [int(inputs['Nearby_Hospitals'])],
        'Nearby_Metro_Station': [metro_dist],
        'Property_Age': [age],
        'Parking_Availability': [inputs['Parking_Availability']],
        'Security_Features': [inputs['Security_Features']],
        'Property_Age_Group': [age_group],
        'Location_Score': [loc_score],
        'Amenity_Score': [amenity_score]
    }
    
    df_input = pd.DataFrame(features)
    
    # Run prediction
    predicted_price = model.predict(df_input)[0]
    
    # Ensure non-negative price
    predicted_price = max(0.0, predicted_price)
    
    # Calculate price range (e.g., +/- 8% margin for reasonable listing variation)
    margin = predicted_price * 0.08
    min_price = max(0.0, predicted_price - margin)
    max_price = predicted_price + margin
    
    return {
        'price': predicted_price,
        'min_price': min_price,
        'max_price': max_price,
        'location_score': loc_score,
        'amenity_score': amenity_score
    }
