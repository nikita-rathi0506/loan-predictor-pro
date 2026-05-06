import pandas as pd 
import numpy as np 
from sklearn.preprocessing import LabelEncoder 
 
def handle_missing_values(df): 
    """Handle missing values in the dataset""" 
    df = df.copy() 
    # Fill numeric missing values with median 
    numeric_cols = df.select_dtypes(include=[np.number]).columns 
    for col in numeric_cols: 
        df[col].fillna(df[col].median(), inplace=True) 
    # Fill categorical missing values with mode 
    categorical_cols = df.select_dtypes(include=['object']).columns 
    for col in categorical_cols: 
        df[col].fillna(df[col].mode()[0] if len(df[col].mode())  else "Unknown", inplace=True) 
    return df 
 
def encode_categorical(df): 
    """Encode categorical variables""" 
    df = df.copy() 
    label_encoders = {} 
    categorical_cols = df.select_dtypes(include=['object']).columns 
    for col in categorical_cols: 
        le = LabelEncoder() 
        df[col] = le.fit_transform(df[col].astype(str)) 
        label_encoders[col] = le 
    return df, label_encoders 
