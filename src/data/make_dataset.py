import pandas as pd 
import numpy as np 
from pathlib import Path 
 
def load_data(data_path): 
    """Load loan dataset from CSV file""" 
    df = pd.read_csv(data_path) 
    print(f"Data loaded: {df.shape}") 
    return df 
 
def save_data(df, output_path): 
    """Save processed data to CSV""" 
    df.to_csv(output_path, index=False) 
    print(f"Data saved to {output_path}") 
