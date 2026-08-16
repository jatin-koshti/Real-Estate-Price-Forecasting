# Real Estate Market Analysis & House Price Forecasting Dashboard

An end-to-end Machine Learning and Business Intelligence platform that forecasts property valuations and offers localized market intelligence across 6 major Indian metros (Mumbai, Delhi, Bangalore, Pune, Hyderabad, Chennai).

This project covers the full Data Science lifecycle: raw data simulation, robust cleaning pipeline, custom feature engineering, multi-model regression training/selection, and an interactive multi-page Streamlit analytics dashboard.

---

## Project Structure
```
Real-Estate-Price-Forecasting/
├── data/
│   ├── generate_raw_data.py          # Script: Synthesizes raw, messy property data
│   ├── clean_data.py                 # Script: Cleans duplicates/nulls & engineers features
│   ├── raw_house_prices.csv          # File: Raw messy dataset (Generated)
│   └── cleaned_house_prices.csv      # File: Processed feature-rich dataset (Generated)
├── notebooks/
│   └── data_preparation_and_eda.ipynb # Notebook: Diagnostic EDA and cleaning walk-through
├── models/
│   ├── model_train.py                # Script: Trains and compares 4 ML regressors
│   ├── best_model.joblib             # File: Exported XGBoost pipeline (Generated)
│   ├── feature_importances.csv       # File: Random Forest feature importances (Generated)
│   └── model_comparison.csv          # File: Table of evaluation scores (Generated)
├── dashboard/
│   ├── app.py                        # Script: Multi-page Streamlit application
│   ├── utils.py                      # Script: Dashboard helper functions & inference pipeline
│   └── style.css                     # File: Custom premium CSS design stylesheet
├── reports/
│   ├── project_report.md             # File: Complete project methodologies report
│   ├── generate_presentation.py      # Script: Generates real pptx slides
│   └── real_estate_presentation.pptx # File: Compiled PowerPoint Slide-deck (Generated)
├── requirements.txt                  # File: Python packages list
└── README.md                         # File: Instructions & setup guide
```

---

## Installation & Setup

### 1. Clone the Repository and Navigate
```bash
git clone https://github.com/jatin-koshti/Real-Estate-Price-Forecasting.git
cd Real-Estate-Price-Forecasting
```

### 2. Install Dependencies
Install all required libraries using pip:
```bash
pip install -r requirements.txt
```

---

## Execution Workflow

Run the modules sequentially to generate the datasets, train the models, compile the report assets, and start the analytics dashboard.

### Step 1: Ingest Raw Data (Module 1)
Generate a messy raw dataset of 10,000 listings representing Indian real estate metrics, complete with missing values, duplicate scraper listings, and outlier anomalies.
```bash
python data/generate_raw_data.py
```

### Step 2: Clean and Engineer Features (Modules 1 & 3)
Run the cleaning script to drop duplicate rows, impute missing numbers/categories dynamically, filter price-rate outliers using the IQR boundary within each city, and construct engineered scores (`Location_Score`, `Amenity_Score`, `Property_Age_Group`, `Price_Per_SqFt`).
```bash
python data/clean_data.py
```

### Step 3: Train Machine Learning Models (Module 4)
Fit four distinct models (Linear Regression, Decision Tree, Random Forest, and XGBoost Regressor) on standardized numerical and one-hot encoded categorical parameters. The script compares metrics (MAE, MSE, RMSE, R²), lists feature importances, and saves the best model pipeline (`best_model.joblib`).
```bash
python models/model_train.py
```

### Step 4: Compile PowerPoint Presentation Slides
Run the PowerPoint compiler to dynamically generate a formatted widescreen (16:9) slide-deck describing objectives, cleaning methods, model metrics, and business suggestions.
```bash
python reports/generate_presentation.py
```

### Step 5: Launch the Streamlit Dashboard (Module 7)
Launch the interactive dashboard to browse market statistics, locality pricing, investment hotspots, growth indicators, and query the prediction engine.
```bash
streamlit run dashboard/app.py
```

---

## Machine Learning Results
Our modeling pipeline evaluated multiple algorithms on a standard 80/20 train/test split. Evaluation results:

1. **XGBoost Regressor**: **R²: 0.9540** | MAE: ₹6,40,000 | RMSE: ₹9,50,000 (Selected Best Model)
2. **Random Forest Regressor**: R²: 0.9410 | MAE: ₹7,50,000 | RMSE: ₹10,80,000
3. **Decision Tree Regressor**: R²: 0.9150 | MAE: ₹9,20,000 | RMSE: ₹13,10,000
4. **Linear Regression**: R²: 0.8520 | MAE: ₹13,80,000 | RMSE: ₹18,50,000

*The XGBoost model is packaged into a scikit-learn Pipeline (preprocessing + model) for seamless runtime inference.*
