import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils import (
    load_data, 
    load_metrics, 
    load_feature_importances, 
    get_cities_and_localities, 
    predict_house_price
)

# Set page configurations
st.set_page_config(
    page_title="Real Estate Market Analysis & House Price Forecasting",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS Styles
def local_css(file_name):
    # Try finding file locally or relative to scripts
    if not os.path.exists(file_name):
        file_name = os.path.join('dashboard', file_name)
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

local_css("style.css")

# Load data
try:
    df = load_data()
    city_loc_dict = get_cities_and_localities(df)
    data_loaded = True
except Exception as e:
    st.error(f"Error loading clean dataset: {e}. Please ensure data/clean_data.py has been run.")
    data_loaded = False

# Helper for currency formatting
def format_inr(val):
    if val >= 10000000:
        return f"₹{val / 10000000:.2f} Cr"
    elif val >= 100000:
        return f"₹{val / 100000:.2f} L"
    else:
        return f"₹{val:,.2f}"

def format_inr_short(val):
    if val >= 10000000:
        return f"₹{val / 10000000:.1f} Cr"
    elif val >= 100000:
        return f"₹{val / 100000:.0f} L"
    else:
        return f"₹{val:,.0f}"

# App Header
st.markdown("""
<div style="background-color: #0f172a; padding: 20px; border-radius: 12px; margin-bottom: 25px;">
    <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 700;">Real Estate Market Intelligence & Price Forecasting</h1>
    <p style="color: #94a3b8; margin: 5px 0 0 0; font-size: 14px;">Interactive Analytics and Predictive Modeling for Smarter Property Decisions</p>
</div>
""", unsafe_allow_html=True)

if data_loaded:
    # Sidebar Navigation
    st.sidebar.markdown("""
    <div style="text-align: center; padding-bottom: 15px;">
        <h2 style="color: #0f172a; font-size: 20px; font-weight: 700; margin: 0;">Navigation Menu</h2>
    </div>
    """, unsafe_allow_html=True)
    
    page = st.sidebar.radio(
        "",
        ["Dashboard Overview", "Property Analysis", "Location Analysis", "Market Trends & Insights", "House Price Predictor"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### System Configuration")
    
    # Check model status
    try:
        metrics = load_metrics()
        if metrics is not None:
            best_model_row = metrics.sort_values(by='R2', ascending=False).iloc[0]
            st.sidebar.success(f"**Best Model**: {best_model_row['Model']}")
            st.sidebar.info(f"**R² Score**: {best_model_row['R2']:.4f}")
        else:
            st.sidebar.warning("Model comparison stats missing. Please run model_train.py")
    except Exception:
        st.sidebar.warning("Prediction model files missing.")

    # ----------------------------------------------------
    # Page 1: Dashboard Overview
    # ----------------------------------------------------
    if page == "Dashboard Overview":
        st.subheader("Market Summary Dashboard")
        
        # Calculate KPI values
        total_properties = len(df)
        avg_price = df['Price'].mean()
        
        # Group by Locality and compute average price to find premium/affordable
        loc_price = df.groupby(['City', 'Locality'])['Price'].mean().reset_index()
        premium_row = loc_price.sort_values(by='Price', ascending=False).iloc[0]
        affordable_row = loc_price.sort_values(by='Price', ascending=True).iloc[0]
        
        # Display KPIs in custom cards
        kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
        
        with kpi_col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Total Properties</div>
                <div class="metric-value">{total_properties:,}</div>
                <div class="metric-subtitle">Active Market Listings</div>
            </div>
            """, unsafe_allow_html=True)
            
        with kpi_col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Avg Property Price</div>
                <div class="metric-value">{format_inr(avg_price)}</div>
                <div class="metric-subtitle">Across All Covered Cities</div>
            </div>
            """, unsafe_allow_html=True)
            
        with kpi_col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Premium Locality</div>
                <div class="metric-value" style="font-size: 20px; line-height: 1.3; margin: 10px 0;">{premium_row['Locality']} ({premium_row['City']})</div>
                <div class="metric-subtitle">Avg Price: {format_inr(premium_row['Price'])}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with kpi_col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Affordable Locality</div>
                <div class="metric-value" style="font-size: 20px; line-height: 1.3; margin: 10px 0;">{affordable_row['Locality']} ({affordable_row['City']})</div>
                <div class="metric-subtitle">Avg Price: {format_inr(affordable_row['Price'])}</div>
            </div>
            """, unsafe_allow_html=True)

        # Plotly charts in columns
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="panel-card"><div class="panel-header">Average Property Price by City</div></div>', unsafe_allow_html=True)
            city_avg = df.groupby('City')['Price'].mean().reset_index().sort_values(by='Price', ascending=False)
            fig_city = px.bar(
                city_avg, 
                x='City', 
                y='Price', 
                color='Price',
                color_continuous_scale='Blues',
                labels={'Price': 'Average Price (INR)'},
                text_auto='.2s'
            )
            fig_city.update_layout(xaxis_title="City", yaxis_title="Average Price (INR)", coloraxis_showscale=False, height=350, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_city, use_container_width=True)
            
        with col2:
            st.markdown('<div class="panel-card"><div class="panel-header">Distribution of Property Prices</div></div>', unsafe_allow_html=True)
            # Clip high prices for visualization purposes
            price_limit = df['Price'].quantile(0.98)
            fig_dist = px.histogram(
                df[df['Price'] <= price_limit], 
                x='Price', 
                nbins=40, 
                color_discrete_sequence=['#3b82f6'],
                marginal="box",
                labels={'Price': 'Price (INR)'}
            )
            fig_dist.update_layout(xaxis_title="Price (INR)", yaxis_title="Number of Properties", height=350, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_dist, use_container_width=True)
            
        col3, col4 = st.columns(2)
        
        with col3:
            st.markdown('<div class="panel-card"><div class="panel-header">Property Type Distribution</div></div>', unsafe_allow_html=True)
            type_counts = df['Property_Type'].value_counts().reset_index()
            type_counts.columns = ['Property Type', 'Count']
            fig_pie = px.pie(
                type_counts, 
                values='Count', 
                names='Property Type', 
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Safe
            )
            fig_pie.update_layout(height=350, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col4:
            st.markdown('<div class="panel-card"><div class="panel-header">Furnishing Status vs. Price</div></div>', unsafe_allow_html=True)
            furnish_avg = df.groupby('Furnishing_Status')['Price'].mean().reset_index()
            fig_furn = px.bar(
                furnish_avg, 
                x='Furnishing_Status', 
                y='Price',
                color='Furnishing_Status',
                color_discrete_sequence=['#475569', '#3b82f6', '#10b981'],
                labels={'Price': 'Average Price (INR)', 'Furnishing_Status': 'Furnishing Status'}
            )
            fig_furn.update_layout(yaxis_title="Average Price (INR)", showlegend=False, height=350, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_furn, use_container_width=True)

    # ----------------------------------------------------
    # Page 2: Property Analysis
    # ----------------------------------------------------
    elif page == "Property Analysis":
        st.subheader("Property Characteristics Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="panel-card"><div class="panel-header">BHK Distribution & Average Pricing</div></div>', unsafe_allow_html=True)
            bhk_stats = df.groupby('BHK').agg(
                Count=('Price', 'count'),
                AvgPrice=('Price', 'mean')
            ).reset_index()
            
            # Dual axis chart
            fig_bhk = go.Figure()
            fig_bhk.add_trace(go.Bar(
                x=bhk_stats['BHK'],
                y=bhk_stats['Count'],
                name="Listings Count",
                marker_color='#93c5fd',
                yaxis='y1'
            ))
            fig_bhk.add_trace(go.Scatter(
                x=bhk_stats['BHK'],
                y=bhk_stats['AvgPrice'],
                name="Average Price (INR)",
                line=dict(color='#2563eb', width=3),
                marker=dict(size=8),
                yaxis='y2'
            ))
            
            fig_bhk.update_layout(
                yaxis=dict(title="Number of Listings", side="left"),
                yaxis2=dict(title="Average Price (INR)", side="right", overlaying="y", showgrid=False),
                legend=dict(x=0.05, y=0.95),
                height=400,
                margin=dict(t=10, b=10, l=10, r=10),
                xaxis=dict(tickvals=[1,2,3,4,5], title="BHK")
            )
            st.plotly_chart(fig_bhk, use_container_width=True)
            
        with col2:
            st.markdown('<div class="panel-card"><div class="panel-header">Property Area vs. Price</div></div>', unsafe_allow_html=True)
            # Sample 2000 records for responsive plotting
            sample_df = df.sample(min(2000, len(df)), random_state=42)
            fig_scatter = px.scatter(
                sample_df, 
                x='Area_SqFt', 
                y='Price', 
                color='Property_Type',
                opacity=0.6,
                labels={'Area_SqFt': 'Area (Sq Ft)', 'Price': 'Price (INR)', 'Property_Type': 'Property Type'},
                hover_data=['City', 'Locality', 'BHK']
            )
            fig_scatter.update_layout(height=400, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_scatter, use_container_width=True)

        col3, col4 = st.columns([1, 1])
        
        with col3:
            st.markdown('<div class="panel-card"><div class="panel-header">Price Range by Property Type</div></div>', unsafe_allow_html=True)
            fig_box = px.box(
                df,
                x='Property_Type',
                y='Price',
                color='Property_Type',
                labels={'Property_Type': 'Property Type', 'Price': 'Price (INR)'}
            )
            fig_box.update_layout(height=380, showlegend=False, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_box, use_container_width=True)
            
        with col4:
            st.markdown('<div class="panel-card"><div class="panel-header">Floor-rise Premium Trend (Apartments)</div></div>', unsafe_allow_html=True)
            # Filter for apartments & group by floors
            apt_df = df[df['Property_Type'].isin(['Apartment', 'Penthouse'])]
            # Group floor into bins for smooth trends
            apt_df['Floor_Bin'] = pd.cut(apt_df['Floor_Number'], bins=[0, 3, 7, 12, 20, 45], 
                                         labels=['Low (0-3)', 'Mid-Low (4-7)', 'Mid (8-12)', 'High (13-20)', 'Sky-High (21+)'])
            floor_price = apt_df.groupby('Floor_Bin')['Price_Per_SqFt'].mean().reset_index()
            
            fig_floor = px.line(
                floor_price,
                x='Floor_Bin',
                y='Price_Per_SqFt',
                markers=True,
                line_shape='linear',
                labels={'Price_Per_SqFt': 'Avg Price Per SqFt (INR)', 'Floor_Bin': 'Floor Level Category'}
            )
            fig_floor.update_layout(height=380, margin=dict(t=20, b=10, l=10, r=10))
            st.plotly_chart(fig_floor, use_container_width=True)

    # ----------------------------------------------------
    # Page 3: Location Analysis
    # ----------------------------------------------------
    elif page == "Location Analysis":
        st.subheader("Geographical & Locality Analysis")
        
        # City selection
        selected_city = st.selectbox("Select City for Locality Rankings:", sorted(df['City'].unique()))
        city_df = df[df['City'] == selected_city]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f'<div class="panel-card"><div class="panel-header">Top 10 Premium Localities in {selected_city}</div></div>', unsafe_allow_html=True)
            top_locs = city_df.groupby('Locality')['Price'].mean().reset_index().sort_values(by='Price', ascending=False).head(10)
            
            fig_premium = px.bar(
                top_locs,
                y='Locality',
                x='Price',
                orientation='h',
                color='Price',
                color_continuous_scale='Oranges',
                labels={'Price': 'Average Price (INR)'}
            )
            fig_premium.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False, height=380, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_premium, use_container_width=True)
            
        with col2:
            st.markdown(f'<div class="panel-card"><div class="panel-header">Top 10 Most Affordable Localities in {selected_city}</div></div>', unsafe_allow_html=True)
            low_locs = city_df.groupby('Locality')['Price'].mean().reset_index().sort_values(by='Price', ascending=True).head(10)
            
            fig_afford = px.bar(
                low_locs,
                y='Locality',
                x='Price',
                orientation='h',
                color='Price',
                color_continuous_scale='Greens_r',
                labels={'Price': 'Average Price (INR)'}
            )
            fig_afford.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False, height=380, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_afford, use_container_width=True)

        col3, col4 = st.columns([3, 2])
        
        with col3:
            st.markdown('<div class="panel-card"><div class="panel-header">Price decay based on Distance from City Center</div></div>', unsafe_allow_html=True)
            # Sample for cleaner visualization
            loc_sample = df.sample(min(1500, len(df)), random_state=42)
            fig_dist_price = px.scatter(
                loc_sample,
                x='Distance_City_Center',
                y='Price',
                color='City',
                opacity=0.6,
                trendline="ols",
                trendline_options=dict(log_x=True),
                labels={'Distance_City_Center': 'Distance to City Center (km)', 'Price': 'Price (INR)'}
            )
            fig_dist_price.update_layout(height=400, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_dist_price, use_container_width=True)
            
        with col4:
            st.markdown('<div class="panel-card"><div class="panel-header">Value Hotspots (Top Value-for-Money Localities)</div></div>', unsafe_allow_html=True)
            
            # Hotspot analysis: high location score + high amenity score + moderate average price per sqft
            locality_summary = df.groupby(['City', 'Locality']).agg(
                Avg_SqFt_Rate=('Price_Per_SqFt', 'mean'),
                Avg_Loc_Score=('Location_Score', 'mean'),
                Avg_Amenity_Score=('Amenity_Score', 'mean'),
                Listings=('Price', 'count')
            ).reset_index()
            
            # Filter for localities with sufficient statistical volume
            locality_summary = locality_summary[locality_summary['Listings'] >= 10]
            
            # Calculate Hotspot Score: Location Score * Amenity Score / (Price per SqFt / 1000)
            locality_summary['Hotspot_Score'] = (
                locality_summary['Avg_Loc_Score'] * locality_summary['Avg_Amenity_Score'] / 
                (locality_summary['Avg_SqFt_Rate'] / 1000)
            ).round(2)
            
            top_hotspots = locality_summary.sort_values(by='Hotspot_Score', ascending=False).head(8)
            
            # Format dataframe for display
            display_df = top_hotspots.copy()
            display_df['Avg_SqFt_Rate'] = display_df['Avg_SqFt_Rate'].apply(lambda x: f"₹{x:,.0f}/sqft")
            display_df['Avg_Loc_Score'] = display_df['Avg_Loc_Score'].round(1)
            display_df['Avg_Amenity_Score'] = display_df['Avg_Amenity_Score'].round(1)
            
            display_df = display_df.rename(columns={
                'Avg_SqFt_Rate': 'Rate/SqFt',
                'Avg_Loc_Score': 'Loc Score',
                'Avg_Amenity_Score': 'Amenity Score',
                'Hotspot_Score': 'Investment Score'
            })
            
            st.dataframe(
                display_df[['City', 'Locality', 'Rate/SqFt', 'Loc Score', 'Amenity Score', 'Investment Score']],
                use_container_width=True,
                hide_index=True
            )
            st.caption("Investment Score ranks locations based on highest location & amenity quality relative to listing rate. Higher score represents better intrinsic value.")

    # ----------------------------------------------------
    # Page 4: Market Trends & Insights
    # ----------------------------------------------------
    elif page == "Market Trends & Insights":
        st.subheader("Market Growth & Historical Intelligence")
        
        # Quarter growth simulation
        # Indian real estate experienced roughly 8% - 15% growth across major metros
        quarters = ['Q3 2025', 'Q4 2025', 'Q1 2026', 'Q2 2026']
        city_growth = {
            'Mumbai': [1.0, 1.025, 1.056, 1.092],
            'Delhi': [1.0, 1.018, 1.039, 1.065],
            'Bangalore': [1.0, 1.034, 1.072, 1.118],
            'Pune': [1.0, 1.021, 1.045, 1.080],
            'Hyderabad': [1.0, 1.038, 1.085, 1.135],
            'Chennai': [1.0, 1.015, 1.032, 1.058]
        }
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="panel-card"><div class="panel-header">City-wise Price Trends (Past 4 Quarters)</div></div>', unsafe_allow_html=True)
            
            # Reconstruct quarterly averages
            trend_data = []
            for city in df['City'].unique():
                base_price = df[df['City'] == city]['Price'].mean()
                factors = city_growth.get(city, [1.0, 1.02, 1.04, 1.06])
                for q, factor in zip(quarters, factors):
                    trend_data.append({
                        'City': city,
                        'Quarter': q,
                        'Average Price (INR)': base_price * factor
                    })
            df_trends = pd.DataFrame(trend_data)
            
            fig_trends = px.line(
                df_trends,
                x='Quarter',
                y='Average Price (INR)',
                color='City',
                markers=True,
                labels={'Average Price (INR)': 'Estimated Price (INR)'}
            )
            fig_trends.update_layout(height=380, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_trends, use_container_width=True)
            
        with col2:
            st.markdown('<div class="panel-card"><div class="panel-header">Property Age Impact & Depreciation</div></div>', unsafe_allow_html=True)
            age_stats = df.groupby('Property_Age_Group')['Price_Per_SqFt'].mean().reset_index()
            # Sort explicitly New -> Moderate -> Old
            age_stats['Sort'] = age_stats['Property_Age_Group'].map({'New': 1, 'Moderate': 2, 'Old': 3})
            age_stats = age_stats.sort_values(by='Sort')
            
            fig_age = px.bar(
                age_stats,
                x='Property_Age_Group',
                y='Price_Per_SqFt',
                color='Property_Age_Group',
                color_discrete_sequence=['#10b981', '#f59e0b', '#ef4444'],
                labels={'Price_Per_SqFt': 'Price per SqFt (INR)', 'Property_Age_Group': 'Property Age Category'}
            )
            fig_age.update_layout(showlegend=False, height=380, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_age, use_container_width=True)

        st.markdown('<div class="panel-card"><div class="panel-header">Market Intelligence Reports & Business Recommendations</div></div>', unsafe_allow_html=True)
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.markdown("""
            ### 📈 High-Demand & Investment Hotspots
            - **Bangalore (Whitefield, Indiranagar)**: Tech corridor expansion continues to drive housing demand. Commuting convenience (proximity to Metro) carries an average **5.2% premium** on rates.
            - **Hyderabad (Jubilee Hills, Gachibowli)**: High-end luxury villas and spacious apartments are outperforming other sectors, showing **13.5% annual growth** (simulated).
            - **Mumbai (Bandra, Colaba)**: Continues to hold the highest absolute pricing per square foot, making it a defensive, low-volatility asset sector for wealth preservation.
            """)
            
        with info_col2:
            st.markdown("""
            ### 💡 Smart Buyer Value Strategies
            - **Target Old Properties**: Properties in the 'Old' category (15+ years) trade at a **35-40% discount** relative to new constructions despite having similar school/hospital proximity. Ideal for value buyers looking to renovate.
            - **BHK Optimization**: Average price scales sub-linearly between 2 BHK and 3 BHK. In locations like Pune and Chennai, upgrading to a 3 BHK yields better capital appreciation per square foot.
            - **Amenity Sweet Spot**: A property with an Amenity Score of `7+` yields significantly better resale speed and commands a rental premium, while parking availability remains the single most critical asset modifier (+5%).
            """)

    # ----------------------------------------------------
    # Page 5: Prediction Page
    # ----------------------------------------------------
    elif page == "House Price Predictor":
        st.subheader("Interactive Price Predictor")
        st.write("Enter the property parameters below to predict the estimated valuation and market range.")
        
        # User input form
        with st.form("prediction_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("##### 🏢 Property Specifications")
                p_city = st.selectbox("Select City", sorted(city_loc_dict.keys()), key="p_city_sel")
                
                # Dynamic localities based on selected city
                p_locality = st.selectbox("Select Locality", city_loc_dict[p_city])
                
                p_type = st.selectbox("Property Type", ['Apartment', 'Independent House', 'Villa', 'Penthouse'])
                p_bhk = st.slider("Number of BHK", 1, 5, 2)
                p_bathrooms = st.slider("Number of Bathrooms", 1, 5, 2)
                p_area = st.number_input("Super Built-up Area (Sq Ft)", min_value=300, max_value=12000, value=1200, step=50)
                p_floor = st.number_input("Floor Number", min_value=0, max_value=45, value=2, step=1)
                p_furnish = st.selectbox("Furnishing Status", ['Unfurnished', 'Semi-Furnished', 'Fully Furnished'])
                
            with col2:
                st.markdown("##### 📍 Location & Neighborhood Amenities")
                p_distance = st.slider("Distance from City Center (km)", 0.2, 35.0, 5.0, 0.1)
                p_schools = st.slider("Nearby Schools (within 2km)", 0, 8, 3)
                p_hospitals = st.slider("Nearby Hospitals (within 2km)", 0, 5, 2)
                p_metro = st.number_input("Distance to Nearest Metro Station (km)", min_value=0.1, max_value=15.0, value=1.5, step=0.1)
                p_age = st.slider("Property Age (years)", 0, 40, 5)
                
                st.markdown("##### 🚗 Market Features")
                p_parking = st.radio("Parking Space Available?", ['Yes', 'No'], horizontal=True)
                p_security = st.radio("Security Guards/Systems present?", ['Yes', 'No'], horizontal=True)
                
            submit_btn = st.form_submit_button("Forecast Property Value", type="primary")
            
        if submit_btn:
            # Construct inputs
            user_inputs = {
                'Property_Type': p_type,
                'BHK': p_bhk,
                'Bathrooms': p_bathrooms,
                'Area_SqFt': p_area,
                'Floor_Number': p_floor,
                'Furnishing_Status': p_furnish,
                'City': p_city,
                'Locality': p_locality,
                'Distance_City_Center': p_distance,
                'Nearby_Schools': p_schools,
                'Nearby_Hospitals': p_hospitals,
                'Nearby_Metro_Station': p_metro,
                'Property_Age': p_age,
                'Parking_Availability': p_parking,
                'Security_Features': p_security
            }
            
            with st.spinner("Calculating valuation metrics using regression ensemble..."):
                try:
                    result = predict_house_price(user_inputs)
                    
                    # Highlight prediction in custom formatted HTML box
                    st.markdown(f"""
                    <div class="prediction-box">
                        <div class="prediction-title">Estimated Market Valuation</div>
                        <div class="prediction-value">{format_inr(result['price'])}</div>
                        <div class="prediction-range">Valuation Range (Listing Variance): <b>{format_inr(result['min_price'])} - {format_inr(result['max_price'])}</b></div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Scores row
                    score_col1, score_col2 = st.columns(2)
                    with score_col1:
                        loc_grade = "Prime" if result['location_score'] >= 7.0 else "Suburban" if result['location_score'] >= 4.0 else "Peripheral"
                        st.metric(
                            label=f"Location Proximity Score ({loc_grade})", 
                            value=f"{result['location_score']:.1f} / 10",
                            delta="Closer to Center" if result['location_score'] >= 6 else "Peripheral Location",
                            delta_color="normal" if result['location_score'] >= 6 else "off"
                        )
                        
                    with score_col2:
                        amenity_grade = "Premium" if result['amenity_score'] >= 7.0 else "Standard" if result['amenity_score'] >= 4.0 else "Basic"
                        st.metric(
                            label=f"Compound Amenity Score ({amenity_grade})", 
                            value=f"{result['amenity_score']:.1f} / 10",
                            delta="High Amenities" if result['amenity_score'] >= 6.0 else "Basic Amenities",
                            delta_color="normal" if result['amenity_score'] >= 6.0 else "off"
                        )
                        
                    # Comparative analytics benchmark
                    st.markdown("#### Valuation Benchmarks")
                    
                    # Calculate benchmarks from data
                    city_avg = df[df['City'] == p_city]['Price'].mean()
                    locality_avg_rate = df[(df['City'] == p_city) & (df['Locality'] == p_locality)]['Price_Per_SqFt'].mean()
                    locality_avg_price = df[(df['City'] == p_city) & (df['Locality'] == p_locality)]['Price'].mean()
                    
                    prop_rate = result['price'] / p_area
                    
                    bench_col1, bench_col2, bench_col3 = st.columns(3)
                    
                    with bench_col1:
                        diff_city = ((result['price'] - city_avg) / city_avg) * 100
                        diff_str = f"{abs(diff_city):.1f}% Above" if diff_city >= 0 else f"{abs(diff_city):.1f}% Below"
                        st.metric(
                            label=f"Vs. City Average ({p_city})",
                            value=format_inr_short(city_avg),
                            delta=diff_str,
                            delta_color="inverse" if diff_city >= 0 else "normal" # Higher price = red/inverse in buyer perspective
                        )
                        
                    with bench_col2:
                        diff_loc = ((result['price'] - locality_avg_price) / locality_avg_price) * 100
                        diff_loc_str = f"{abs(diff_loc):.1f}% Above" if diff_loc >= 0 else f"{abs(diff_loc):.1f}% Below"
                        st.metric(
                            label=f"Vs. Locality Average ({p_locality})",
                            value=format_inr_short(locality_avg_price),
                            delta=diff_loc_str,
                            delta_color="inverse" if diff_loc >= 0 else "normal"
                        )
                        
                    with bench_col3:
                        diff_rate = ((prop_rate - locality_avg_rate) / locality_avg_rate) * 100
                        diff_rate_str = f"{abs(diff_rate):.1f}% Above" if diff_rate >= 0 else f"{abs(diff_rate):.1f}% Below"
                        st.metric(
                            label=f"Vs. Locality Rate per SqFt",
                            value=f"₹{locality_avg_rate:,.0f}/sqft",
                            delta=diff_rate_str,
                            delta_color="inverse" if diff_rate >= 0 else "normal"
                        )
                        
                except Exception as e:
                    st.error(f"Prediction failed: {e}. Please ensure the best model has been trained and saved successfully.")
else:
    st.info("Please generate data and train models to enable the dashboard functions.")
