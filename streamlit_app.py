import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import joblib
from datetime import datetime, timedelta
import requests
import json

# Page configuration
st.set_page_config(
    page_title="Travel Analytics Dashboard",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    try:
        flights_df = pd.read_csv('flights.csv')
        users_df = pd.read_csv('users.csv')
        hotels_df = pd.read_csv('hotels.csv')
        return flights_df, users_df, hotels_df
    except FileNotFoundError as e:
        st.error(f"Data file not found: {e}")
        return None, None, None

# Load models
@st.cache_resource
def load_models():
    try:
        # Load recommendation system components
        user_item_matrix = joblib.load('user_item_matrix.pkl')
        hotel_features = joblib.load('hotel_features.pkl')
        user_preferences = joblib.load('user_preferences.pkl')
        return user_item_matrix, hotel_features, user_preferences
    except FileNotFoundError:
        st.warning("Model files not found. Please ensure models are trained and saved.")
        return None, None, None

def main():
    # Header
    st.markdown('<h1 class="main-header">✈️ Travel Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    flights_df, users_df, hotels_df = load_data()
    
    if flights_df is None:
        st.error("Unable to load data. Please check if data files exist.")
        return
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Overview", "Flight Analytics", "Hotel Recommendations", "User Insights", "Price Prediction"]
    )
    
    if page == "Overview":
        show_overview(flights_df, users_df, hotels_df)
    elif page == "Flight Analytics":
        show_flight_analytics(flights_df)
    elif page == "Hotel Recommendations":
        show_hotel_recommendations(hotels_df, users_df)
    elif page == "User Insights":
        show_user_insights(users_df, flights_df, hotels_df)
    elif page == "Price Prediction":
        show_price_prediction()

def show_overview(flights_df, users_df, hotels_df):
    st.header("📊 Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Flights", len(flights_df))
    with col2:
        st.metric("Total Users", len(users_df))
    with col3:
        st.metric("Total Hotels", len(hotels_df))
    with col4:
        st.metric("Total Revenue", f"${flights_df['price'].sum():,.2f}")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Flight type distribution
        flight_type_counts = flights_df['flightType'].value_counts()
        fig = px.pie(values=flight_type_counts.values, names=flight_type_counts.index, 
                     title="Flight Type Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Price distribution
        fig = px.histogram(flights_df, x='price', nbins=50, title="Price Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    # Top routes
    st.subheader("Top 10 Routes")
    top_routes = flights_df.groupby(['from', 'to']).size().sort_values(ascending=False).head(10)
    st.bar_chart(top_routes)

def show_flight_analytics(flights_df):
    st.header("✈️ Flight Analytics")
    
    # Date range filter
    flights_df['date'] = pd.to_datetime(flights_df['date'])
    min_date = flights_df['date'].min()
    max_date = flights_df['date'].max()
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", min_date)
    with col2:
        end_date = st.date_input("End Date", max_date)
    
    # Filter data
    filtered_df = flights_df[(flights_df['date'].dt.date >= start_date) & 
                           (flights_df['date'].dt.date <= end_date)]
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Flights", len(filtered_df))
    with col2:
        st.metric("Average Price", f"${filtered_df['price'].mean():.2f}")
    with col3:
        st.metric("Average Distance", f"{filtered_df['distance'].mean():.0f} km")
    with col4:
        st.metric("Average Duration", f"{filtered_df['time'].mean():.1f} hours")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Price by flight type
        fig = px.box(filtered_df, x='flightType', y='price', title="Price by Flight Type")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Distance vs Price
        fig = px.scatter(filtered_df, x='distance', y='price', color='flightType',
                        title="Distance vs Price")
        st.plotly_chart(fig, use_container_width=True)
    
    # Time series analysis
    st.subheader("Price Trends Over Time")
    daily_prices = filtered_df.groupby(filtered_df['date'].dt.date)['price'].mean()
    fig = px.line(x=daily_prices.index, y=daily_prices.values, title="Average Daily Prices")
    st.plotly_chart(fig, use_container_width=True)

def show_hotel_recommendations(hotels_df, users_df):
    st.header("🏨 Hotel Recommendations")
    
    # Load models
    user_item_matrix, hotel_features, user_preferences = load_models()
    
    if user_item_matrix is None:
        st.warning("Recommendation models not available. Please train the models first.")
        return
    
    # User selection
    user_code = st.selectbox("Select User", users_df['code'].tolist())
    
    # Get user info
    user_info = users_df[users_df['code'] == user_code].iloc[0]
    st.write(f"**User:** {user_info['name']} ({user_info['gender']}, {user_info['age']} years old)")
    
    # Get recommendations
    if st.button("Get Recommendations"):
        # Simple recommendation based on user preferences
        user_hotels = hotels_df[hotels_df['userCode'] == user_code]
        
        if len(user_hotels) > 0:
            # Get user's preferred price range
            avg_price = user_hotels['price'].mean()
            price_range = user_hotels['price'].std()
            
            # Filter hotels within price range
            recommended_hotels = hotels_df[
                (hotels_df['price'] >= avg_price - price_range) &
                (hotels_df['price'] <= avg_price + price_range)
            ].head(10)
            
            st.subheader("Recommended Hotels")
            for _, hotel in recommended_hotels.iterrows():
                st.write(f"**{hotel['name']}** in {hotel['place']} - ${hotel['price']:.2f}")
        else:
            st.info("No previous bookings found. Showing popular hotels.")
            popular_hotels = hotels_df.groupby(['name', 'place'])['price'].mean().sort_values(ascending=False).head(10)
            for (name, place), price in popular_hotels.items():
                st.write(f"**{name}** in {place} - ${price:.2f}")

def show_user_insights(users_df, flights_df, hotels_df):
    st.header("👥 User Insights")
    
    # Gender distribution
    col1, col2 = st.columns(2)
    
    with col1:
        gender_counts = users_df['gender'].value_counts()
        fig = px.pie(values=gender_counts.values, names=gender_counts.index, 
                     title="Gender Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Age distribution
        fig = px.histogram(users_df, x='age', nbins=20, title="Age Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    # Travel behavior by gender
    st.subheader("Travel Behavior by Gender")
    
    # Merge data
    user_flights = flights_df.merge(users_df, left_on='userCode', right_on='code')
    user_hotels = hotels_df.merge(users_df, left_on='userCode', right_on='code')
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Average spending by gender
        gender_spending = user_flights.groupby('gender')['price'].mean()
        fig = px.bar(x=gender_spending.index, y=gender_spending.values, 
                     title="Average Flight Spending by Gender")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Travel frequency by gender
        gender_frequency = user_flights.groupby('gender').size()
        fig = px.bar(x=gender_frequency.index, y=gender_frequency.values,
                     title="Travel Frequency by Gender")
        st.plotly_chart(fig, use_container_width=True)

def show_price_prediction():
    st.header("💰 Flight Price Prediction")
    
    # API endpoint
    api_url = st.text_input("API Endpoint", "http://localhost:5000/predict_flight_price")
    
    # Input form
    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            flight_type = st.selectbox("Flight Type", ["Economy", "Business", "First Class"])
            agency = st.selectbox("Agency", ["Airline A", "Airline B", "Airline C"])
            from_city = st.selectbox("From", ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"])
            to_city = st.selectbox("To", ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"])
        
        with col2:
            time = st.number_input("Duration (hours)", min_value=1.0, max_value=24.0, value=5.0)
            distance = st.number_input("Distance (km)", min_value=100, max_value=10000, value=1000)
            date = st.date_input("Date", datetime.now().date())
        
        submitted = st.form_submit_button("Predict Price")
        
        if submitted:
            # Prepare request data
            data = {
                "flightType": flight_type,
                "agency": agency,
                "from": from_city,
                "to": to_city,
                "time": time,
                "distance": distance,
                "date": date.strftime("%m/%d/%Y")
            }
            
            try:
                # Make API request
                response = requests.post(api_url, json=data)
                
                if response.status_code == 200:
                    result = response.json()
                    predicted_price = result['predicted_price']
                    
                    st.success(f"Predicted Price: ${predicted_price:,.2f}")
                    
                    # Display prediction details
                    st.subheader("Prediction Details")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Predicted Price", f"${predicted_price:,.2f}")
                    with col2:
                        st.metric("Price per KM", f"${predicted_price/distance:.2f}")
                    with col3:
                        st.metric("Price per Hour", f"${predicted_price/time:.2f}")
                else:
                    st.error(f"API Error: {response.status_code}")
                    st.error(response.text)
            except requests.exceptions.RequestException as e:
                st.error(f"Connection Error: {e}")
                st.info("Make sure the API server is running on the specified endpoint.")

if __name__ == "__main__":
    main()
