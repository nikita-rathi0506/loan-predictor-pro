import streamlit as st
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Loan Amount Predictor",
    page_icon="💰",
    layout="wide"
)

# Load model and preprocessors
@st.cache_resource
def load_artifacts():
    """Load trained model, scaler, and label encoders"""
    model_path = Path('models/best_loan_model.pkl')
    scaler_path = Path('models/scaler.pkl')
    
    if model_path.exists() and scaler_path.exists():
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
        return model, scaler
    else:
        return None, None

def main():
    st.title("🏦 Loan Amount Prediction App")
    st.markdown("### Predict how much loan will be approved based on your profile")
    st.markdown("---")
    
    # Load model
    model, scaler = load_artifacts()
    
    if model is None:
        st.warning("""
        ### ⚠️ Model not found!
        Please train the model first by running:
        ```bash
        python train_model_simple.py