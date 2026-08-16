import os
import numpy as np
import pandas as pd

def clean_and_feature_engineer(raw_path, cleaned_path):
    print(f"Loading raw dataset from {raw_path}...")
    df = pd.read_csv(raw_path)
    print(f"Initial shape: {df.shape}")
    
    # ----------------------------------------------------
    # Module 1: Data Cleaning
    # ----------------------------------------------------
    
    # 1. Remove duplicates
    duplicate_count = df.duplicated().sum()
    df = df.drop_duplicates()
    print(f"Removed {duplicate_count} duplicate records. Shape after drop: {df.shape}")
    
    # 2. Handle missing values
    # Furnishing Status (Categorical): Fill with mode
    furnishing_mode = df['Furnishing_Status'].mode()[0]
    df['Furnishing_Status'] = df['Furnishing_Status'].fillna(furnishing_mode)
    
    # Bathrooms: Impute using median bathrooms grouped by BHK (since bathrooms scale with BHK)
    # If a certain BHK is missing entirely, fallback to global median
    bhk_median_bath = df.groupby('BHK')['Bathrooms'].median().to_dict()
    global_median_bath = df['Bathrooms'].median()
    
    def fill_bath(row):
        if pd.isna(row['Bathrooms']):
            return bhk_median_bath.get(row['BHK'], global_median_bath)
        return row['Bathrooms']
        
    df['Bathrooms'] = df.apply(fill_bath, axis=1)
    
    # Distance from City Center: Fill with median distance for the respective City
    city_median_dist = df.groupby('City')['Distance_City_Center'].median().to_dict()
    global_median_dist = df['Distance_City_Center'].median()
    
    def fill_dist(row):
        if pd.isna(row['Distance_City_Center']):
            return city_median_dist.get(row['City'], global_median_dist)
        return row['Distance_City_Center']
        
    df['Distance_City_Center'] = df.apply(fill_dist, axis=1)
    
    # Property Age: Fill with median property age for the respective City
    city_median_age = df.groupby('City')['Property_Age'].median().to_dict()
    global_median_age = df['Property_Age'].median()
    
    def fill_age(row):
        if pd.isna(row['Property_Age']):
            return city_median_age.get(row['City'], global_median_age)
        return row['Property_Age']
        
    df['Property_Age'] = df.apply(fill_age, axis=1)
    
    print("Imputed missing values successfully.")
    
    # 3. Detect and remove outliers
    # We calculate the temporary price per sqft to identify price outliers within each city
    temp_price_per_sqft = df['Price'] / df['Area_SqFt']
    df_clean_list = []
    
    for city in df['City'].unique():
        city_mask = df['City'] == city
        city_df = df[city_mask].copy()
        
        # Calculate price per sqft for outlier detection in this city
        city_price_sqft = city_df['Price'] / city_df['Area_SqFt']
        
        q1 = city_price_sqft.quantile(0.25)
        q3 = city_price_sqft.quantile(0.75)
        iqr = q3 - q1
        
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        
        # Keep properties within IQR limits
        clean_mask = (city_price_sqft >= lower_bound) & (city_price_sqft <= upper_bound)
        city_df_clean = city_df[clean_mask]
        df_clean_list.append(city_df_clean)
        
        print(f"  {city}: Removed {sum(~clean_mask)} outlier properties out of {len(city_df)}.")
        
    df = pd.concat(df_clean_list, ignore_index=True)
    print(f"Shape after removing outliers: {df.shape}")
    
    # ----------------------------------------------------
    # Module 3: Feature Engineering
    # ----------------------------------------------------
    print("Engineering new features...")
    
    # 1. Price Per Square Foot
    df['Price_Per_SqFt'] = df['Price'] / df['Area_SqFt']
    
    # 2. Location Score: 10 * exp(-0.08 * Distance_City_Center)
    # Closer to city center = higher score (decays from 10 to ~1 as distance increases)
    df['Location_Score'] = 10 * np.exp(-0.08 * df['Distance_City_Center'])
    df['Location_Score'] = df['Location_Score'].round(2)
    
    # 3. Amenity Score (0 to 10 scale)
    # Sum of: Parking (2), Security (2), Schools (up to 2), Hospitals (up to 2), Metro proximity (up to 2)
    def compute_amenity_score(row):
        score = 0.0
        if row['Parking_Availability'] == 'Yes':
            score += 2.0
        if row['Security_Features'] == 'Yes':
            score += 2.0
            
        # Metro distance: < 2km = 2 pts, < 5km = 1 pt, else 0
        if row['Nearby_Metro_Station'] < 2.0:
            score += 2.0
        elif row['Nearby_Metro_Station'] < 5.0:
            score += 1.0
            
        # Schools: 0.5 pts per school, max 2.0
        score += min(2.0, row['Nearby_Schools'] * 0.5)
        
        # Hospitals: 0.5 pts per hospital, max 2.0
        score += min(2.0, row['Nearby_Hospitals'] * 0.5)
        
        return round(score, 2)
        
    df['Amenity_Score'] = df.apply(compute_amenity_score, axis=1)
    
    # 4. Property Age Group
    def age_group(age):
        if age <= 5:
            return 'New'
        elif age <= 15:
            return 'Moderate'
        else:
            return 'Old'
            
    df['Property_Age_Group'] = df['Property_Age'].apply(age_group)
    
    # Save cleaned and engineered dataset
    df.to_csv(cleaned_path, index=False)
    print(f"Data cleaning and feature engineering complete. Saved to '{cleaned_path}'. Shape: {df.shape}")
    print(df.head(3))

if __name__ == '__main__':
    raw_csv = 'data/raw_house_prices.csv'
    cleaned_csv = 'data/cleaned_house_prices.csv'
    
    if not os.path.exists(raw_csv):
        print(f"Raw data file {raw_csv} not found! Please run generate_raw_data.py first.")
    else:
        clean_and_feature_engineer(raw_csv, cleaned_csv)
