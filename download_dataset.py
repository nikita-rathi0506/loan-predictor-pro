import pandas as pd

# Download dataset
url = "https://huggingface.co/spaces/Obakeneesan/Milestone02/resolve/main/loan_prediction.csv"
df = pd.read_csv(url)

# Save to datasets folder
df.to_csv('datasets/train.csv', index=False)
print("Dataset downloaded successfully!")
print(f"Dataset shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
