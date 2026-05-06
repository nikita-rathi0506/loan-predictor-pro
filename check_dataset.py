import pandas as pd

# Try to load the dataset
try:
    df = pd.read_csv('datasets/train.csv')
    print("✅ Dataset loaded successfully!")
    print(f"Dataset shape: {df.shape}")
    print(f"\nFirst 5 rows:")
    print(df.head())
    print(f"\nColumn names:")
    print(list(df.columns))
    print(f"\nDataset info:")
    print(df.info())
except Exception as e:
    print(f"❌ Error loading dataset: {e}")