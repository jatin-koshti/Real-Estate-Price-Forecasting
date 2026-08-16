import os
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def train_and_evaluate(cleaned_path, models_dir):
    print(f"Loading cleaned dataset from {cleaned_path}...")
    df = pd.read_csv(cleaned_path)
    
    # Define target and features
    # Price_Per_SqFt is excluded because it's derived directly from target Price (leakage)
    y = df['Price']
    X = df.drop(columns=['Price', 'Price_Per_SqFt'])
    
    # Categorical and numerical column lists
    categorical_cols = ['Property_Type', 'Furnishing_Status', 'City', 'Locality', 
                        'Parking_Availability', 'Security_Features', 'Property_Age_Group']
    
    numerical_cols = ['BHK', 'Bathrooms', 'Area_SqFt', 'Floor_Number', 
                      'Distance_City_Center', 'Nearby_Schools', 'Nearby_Hospitals', 
                      'Nearby_Metro_Station', 'Property_Age', 'Location_Score', 'Amenity_Score']
    
    print(f"Features: {X.shape[1]} total features ({len(categorical_cols)} categorical, {len(numerical_cols)} numerical)")
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"Train set size: {X_train.shape[0]} samples, Test set size: {X_test.shape[0]} samples")
    
    # Define Preprocessing pipeline
    numerical_transformer = StandardScaler()
    categorical_transformer = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numerical_transformer, numerical_cols),
            ('cat', categorical_transformer, categorical_cols)
        ])
        
    # Define Models
    models = {
        'Linear Regression': LinearRegression(),
        'Decision Tree Regressor': DecisionTreeRegressor(random_state=42, max_depth=15),
        'Random Forest Regressor': RandomForestRegressor(random_state=42, n_estimators=100, max_depth=15, n_jobs=-1),
        'XGBoost Regressor': XGBRegressor(random_state=42, n_estimators=150, max_depth=6, learning_rate=0.1, n_jobs=-1)
    }
    
    # Evaluate and compare models
    results = {}
    pipelines = {}
    
    print("\nTraining models and evaluating...")
    for name, model in models.items():
        print(f"Training {name}...")
        
        # Create pipeline: preprocess features first, then fit regressor
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', model)
        ])
        
        # Fit
        pipeline.fit(X_train, y_train)
        
        # Predict
        y_pred = pipeline.predict(X_test)
        
        # Evaluate
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            'MAE': mae,
            'MSE': mse,
            'RMSE': rmse,
            'R2': r2
        }
        pipelines[name] = pipeline
        
        print(f"  {name} - R2: {r2:.4f} | MAE: {mae:.2f}")

    # Output comparison table
    print("\n" + "="*70)
    print(f"{'Model Name':<30} | {'R2 Score':<10} | {'MAE (INR)':<12} | {'RMSE (INR)':<12}")
    print("="*70)
    for name, metrics in results.items():
        print(f"{name:<30} | {metrics['R2']:<10.4f} | {metrics['MAE']:<12.2f} | {metrics['RMSE']:<12.2f}")
    print("="*70)
    
    # Select best model based on R2 score
    best_model_name = max(results, key=lambda k: results[k]['R2'])
    best_pipeline = pipelines[best_model_name]
    best_r2 = results[best_model_name]['R2']
    
    print(f"\nBest Model: '{best_model_name}' with R2 Score of {best_r2:.4f}")
    
    # Save the best model pipeline
    os.makedirs(models_dir, exist_ok=True)
    best_model_path = os.path.join(models_dir, 'best_model.joblib')
    joblib.dump(best_pipeline, best_model_path)
    print(f"Best model pipeline successfully saved to '{best_model_path}'")
    
    # Also calculate and print feature importances from Tree/Forest models if possible
    # We can inspect feature importance from the best model or Random Forest
    try:
        rf_pipeline = pipelines['Random Forest Regressor']
        # Retrieve feature names after one-hot encoding
        ohe = rf_pipeline.named_steps['preprocessor'].named_transformers_['cat']
        encoded_cat_cols = list(ohe.get_feature_names_out(categorical_cols))
        feature_names = numerical_cols + encoded_cat_cols
        
        importances = rf_pipeline.named_steps['regressor'].feature_importances_
        feature_imp_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': importances
        }).sort_values(by='Importance', ascending=False)
        
        print("\nTop 10 Feature Importances (from Random Forest):")
        print(feature_imp_df.head(10).to_string(index=False))
        
        # Save feature importance to csv for the dashboard
        feature_imp_df.to_csv(os.path.join(models_dir, 'feature_importances.csv'), index=False)
        
    except Exception as e:
        print(f"Could not extract feature importances: {e}")
        
    # Save training metrics to a text file for reporting
    metrics_path = os.path.join(models_dir, 'model_comparison.csv')
    pd.DataFrame(results).T.to_csv(metrics_path, index_label='Model')
    print(f"Metrics saved to '{metrics_path}'")

if __name__ == '__main__':
    cleaned_csv = 'data/cleaned_house_prices.csv'
    models_path = 'models'
    
    if not os.path.exists(cleaned_csv):
        print(f"Cleaned dataset file {cleaned_csv} not found! Please run clean_data.py first.")
    else:
        train_and_evaluate(cleaned_csv, models_path)
