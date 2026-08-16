import os
import numpy as np
import pandas as pd

def generate_dataset():
    np.random.seed(42)
    n_samples = 10000

    # City and Locality definitions with premium coefficients
    city_data = {
        'Mumbai': {
            'localities': ['Bandra', 'Andheri', 'Colaba', 'Borivali', 'Thane'],
            'base_rate': 25000,
            'locality_multipliers': [2.2, 1.2, 2.5, 0.9, 0.7]
        },
        'Delhi': {
            'localities': ['Connaught Place', 'Dwarka', 'Saket', 'Vasant Kunj', 'Karol Bagh'],
            'base_rate': 15000,
            'locality_multipliers': [2.0, 1.0, 1.3, 1.5, 1.1]
        },
        'Bangalore': {
            'localities': ['Koramangala', 'Indiranagar', 'Whitefield', 'HSR Layout', 'Jayanagar'],
            'base_rate': 10000,
            'locality_multipliers': [1.4, 1.5, 1.1, 1.2, 1.3]
        },
        'Pune': {
            'localities': ['Koregaon Park', 'Kothrud', 'Hinjewadi', 'Baner', 'Hadapsar'],
            'base_rate': 8500,
            'locality_multipliers': [1.6, 1.1, 0.9, 1.0, 0.8]
        },
        'Hyderabad': {
            'localities': ['Gachibowli', 'Jubilee Hills', 'Madhapur', 'Banjara Hills', 'Kondapur'],
            'base_rate': 9000,
            'locality_multipliers': [1.2, 2.2, 1.3, 2.0, 1.0]
        },
        'Chennai': {
            'localities': ['Adyar', 'T. Nagar', 'Velachery', 'OMR', 'Mylapore'],
            'base_rate': 8500,
            'locality_multipliers': [1.4, 1.3, 1.0, 0.8, 1.2]
        }
    }

    cities = list(city_data.keys())
    
    # Randomly select cities
    selected_cities = np.random.choice(cities, size=n_samples)
    
    # Lists to store generated features
    localities = []
    base_rates = []
    locality_multipliers = []
    
    for city in selected_cities:
        locs = city_data[city]['localities']
        mults = city_data[city]['locality_multipliers']
        idx = np.random.choice(len(locs))
        localities.append(locs[idx])
        base_rates.append(city_data[city]['base_rate'])
        locality_multipliers.append(mults[idx])

    # Property details
    property_types = np.random.choice(['Apartment', 'Independent House', 'Villa', 'Penthouse'], 
                                      size=n_samples, p=[0.60, 0.25, 0.10, 0.05])
    
    # BHK distribution
    bhks = np.random.choice([1, 2, 3, 4, 5], size=n_samples, p=[0.15, 0.40, 0.30, 0.10, 0.05])
    
    # Bathrooms - highly correlated with BHK
    bathrooms = []
    for bhk in bhks:
        # standard bathrooms = BHK, sometimes +/- 1, min 1, max 5
        bath = bhk + np.random.choice([-1, 0, 1], p=[0.1, 0.7, 0.2])
        bath = max(1, min(5, bath))
        bathrooms.append(bath)
    bathrooms = np.array(bathrooms)
    
    # Area (sq ft) - correlates with BHK and Property Type
    areas = []
    for i, bhk in enumerate(bhks):
        p_type = property_types[i]
        # Base ranges
        if bhk == 1:
            area = np.random.randint(450, 850)
        elif bhk == 2:
            area = np.random.randint(800, 1400)
        elif bhk == 3:
            area = np.random.randint(1200, 2200)
        elif bhk == 4:
            area = np.random.randint(2000, 3800)
        else: # 5 BHK
            area = np.random.randint(3500, 7500)
            
        # Type modifications
        if p_type == 'Villa':
            area = int(area * 1.3)
        elif p_type == 'Penthouse':
            area = int(area * 1.2)
        elif p_type == 'Independent House':
            area = int(area * 1.1)
            
        areas.append(area)
    areas = np.array(areas)

    # Floor Number (Villas and houses have floor 0-2, apartments/penthouses have more)
    floors = []
    for p_type in property_types:
        if p_type in ['Independent House', 'Villa']:
            floor = np.random.choice([0, 1, 2], p=[0.5, 0.4, 0.1])
        elif p_type == 'Penthouse':
            floor = np.random.randint(10, 35)
        else: # Apartment
            floor = np.random.randint(0, 30)
        floors.append(floor)
    floors = np.array(floors)

    furnishing = np.random.choice(['Unfurnished', 'Semi-Furnished', 'Fully Furnished'], 
                                  size=n_samples, p=[0.3, 0.5, 0.2])

    # Location details
    distances = np.random.uniform(0.5, 28.0, size=n_samples)
    schools = np.random.randint(0, 7, size=n_samples)
    hospitals = np.random.randint(0, 5, size=n_samples)
    metro_distances = np.random.uniform(0.1, 10.0, size=n_samples)

    # Market details
    property_ages = np.random.randint(0, 35, size=n_samples)
    parking = np.random.choice(['Yes', 'No'], size=n_samples, p=[0.75, 0.25])
    security = np.random.choice(['Yes', 'No'], size=n_samples, p=[0.8, 0.2])

    # Calculate realistic target prices
    prices = []
    for i in range(n_samples):
        # Base Price = Area * Base Rate * Locality Multiplier
        base_p = areas[i] * base_rates[i] * locality_multipliers[i]
        
        # Property Type premium
        type_mult = 1.0
        if property_types[i] == 'Villa':
            type_mult = 1.35
        elif property_types[i] == 'Penthouse':
            type_mult = 1.45
        elif property_types[i] == 'Independent House':
            type_mult = 1.15
            
        # Distance discount (price drops close to 1.8% per km away from center)
        dist_discount = max(0.5, 1.0 - (distances[i] * 0.018))
        
        # Furnishing Premium
        furnish_mult = 1.0
        if furnishing[i] == 'Fully Furnished':
            furnish_mult = 1.12
        elif furnishing[i] == 'Semi-Furnished':
            furnish_mult = 1.05
            
        # Age depreciation (reduces value by 1.2% per year, max 35%)
        age_deprec = max(0.65, 1.0 - (property_ages[i] * 0.012))
        
        # Amenities premium
        amenity_mult = 1.0
        if parking[i] == 'Yes':
            amenity_mult += 0.05
        if security[i] == 'Yes':
            amenity_mult += 0.03
        if metro_distances[i] < 2.0:
            amenity_mult += 0.05
        if schools[i] > 3:
            amenity_mult += 0.02
        if hospitals[i] > 2:
            amenity_mult += 0.02
            
        # Floor factor: slight increase for high floor apartments
        floor_mult = 1.0
        if property_types[i] in ['Apartment', 'Penthouse'] and floors[i] > 5:
            floor_mult += (floors[i] - 5) * 0.003
            
        # Compute total price
        price = base_p * type_mult * dist_discount * furnish_mult * age_deprec * amenity_mult * floor_mult
        
        # Add random variance (noise)
        noise = np.random.normal(1.0, 0.07) # std dev of 7%
        price = price * noise
        
        # Ensure minimum price based on area
        price = max(area * 1500, price)
        prices.append(int(price))
        
    prices = np.array(prices)

    # ----------------------------------------------------
    # Inject Messy Data: Outliers, Missing Values, Duplicates
    # ----------------------------------------------------
    
    # 1. Missing values (impute later)
    # Bathrooms: 1.5% missing
    bathrooms_float = bathrooms.astype(float)
    missing_bath_indices = np.random.choice(n_samples, size=int(n_samples * 0.015), replace=False)
    bathrooms_float[missing_bath_indices] = np.nan
    
    # Distance from City Center: 2% missing
    distances_float = distances.copy()
    missing_dist_indices = np.random.choice(n_samples, size=int(n_samples * 0.02), replace=False)
    distances_float[missing_dist_indices] = np.nan
    
    # Property Age: 2.5% missing
    age_float = property_ages.astype(float)
    missing_age_indices = np.random.choice(n_samples, size=int(n_samples * 0.025), replace=False)
    age_float[missing_age_indices] = np.nan
    
    # Furnishing Status: 1% missing (categorical)
    furnishing_obj = furnishing.astype(object)
    missing_furnish_indices = np.random.choice(n_samples, size=int(n_samples * 0.01), replace=False)
    furnishing_obj[missing_furnish_indices] = np.nan

    # 2. Outliers (detect and filter later)
    # High price outliers (luxury properties - priced at 3x to 4x standard)
    high_outlier_indices = np.random.choice(n_samples, size=int(n_samples * 0.01), replace=False)
    prices[high_outlier_indices] = prices[high_outlier_indices] * np.random.uniform(3.0, 4.5, size=len(high_outlier_indices))
    
    # Low price outliers (distressed sales or typos - priced at 0.15x to 0.25x standard)
    low_outlier_indices = np.random.choice(
        [idx for idx in range(n_samples) if idx not in high_outlier_indices], 
        size=int(n_samples * 0.01), 
        replace=False
    )
    prices[low_outlier_indices] = prices[low_outlier_indices] * np.random.uniform(0.15, 0.25, size=len(low_outlier_indices))

    # Construct DataFrame
    df = pd.DataFrame({
        'Property_Type': property_types,
        'BHK': bhks,
        'Bathrooms': bathrooms_float,
        'Area_SqFt': areas,
        'Floor_Number': floors,
        'Furnishing_Status': furnishing_obj,
        'City': selected_cities,
        'Locality': localities,
        'Distance_City_Center': distances_float,
        'Nearby_Schools': schools,
        'Nearby_Hospitals': hospitals,
        'Nearby_Metro_Station': metro_distances,
        'Property_Age': age_float,
        'Parking_Availability': parking,
        'Security_Features': security,
        'Price': prices
    })
    
    # 3. Add duplicates (approx 150 rows)
    dup_indices = np.random.choice(n_samples, size=150, replace=False)
    df_dups = df.iloc[dup_indices].copy()
    df = pd.concat([df, df_dups], ignore_index=True)
    
    # Shuffle dataframe
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

if __name__ == '__main__':
    print("Generating raw real estate dataset...")
    df = generate_dataset()
    
    # Ensure data directory exists
    os.makedirs('data', exist_ok=True)
    
    output_path = 'data/raw_house_prices.csv'
    df.to_csv(output_path, index=False)
    print(f"Dataset generated and saved successfully to '{output_path}'. Shape: {df.shape}")
    print(df.head(3))
