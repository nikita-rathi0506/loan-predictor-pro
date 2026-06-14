# train_fixed.py - Fixed training script
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("LOAN AMOUNT PREDICTION MODEL TRAINING (FIXED)")
print("="*60)

# Load dataset
print("\n1. Loading dataset...")
df = pd.read_csv('datasets/train.csv')
print(f"   Loaded {len(df)} records")

# Drop rows where LoanAmount is missing (target variable)
print("\n2. Dropping rows with missing LoanAmount...")
before = len(df)
df = df.dropna(subset=['LoanAmount'])
after = len(df)
print(f"   Removed {before - after} rows with missing loan amount")
print(f"   Remaining: {after} records")

# Handle missing values in other columns
print("\n3. Handling missing values...")
df['Gender'].fillna(df['Gender'].mode()[0], inplace=True)
df['Married'].fillna(df['Married'].mode()[0], inplace=True)
df['Dependents'].fillna(df['Dependents'].mode()[0], inplace=True)
df['Self_Employed'].fillna(df['Self_Employed'].mode()[0], inplace=True)
df['Loan_Amount_Term'].fillna(df['Loan_Amount_Term'].mode()[0], inplace=True)
df['Credit_History'].fillna(df['Credit_History'].mode()[0], inplace=True)
print("   Missing values handled")

# Encode categorical variables
print("\n4. Encoding categorical variables...")
categorical_cols = ['Gender', 'Married', 'Dependents', 'Education', 'Self_Employed', 'Property_Area']

label_encoders = {}
for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le
    print(f"   Encoded {col}")

# Create additional features
print("\n5. Creating derived features...")
df['TotalIncome'] = df['ApplicantIncome'] + df['CoapplicantIncome']
df['IncomePerPerson'] = df['TotalIncome'] / (df['Dependents'].astype(int) + 1)
print("   Created: TotalIncome, IncomePerPerson")

# Prepare features
print("\n6. Preparing features for modeling...")
feature_cols = ['ApplicantIncome', 'CoapplicantIncome', 'Credit_History', 'Loan_Amount_Term',
                'Gender', 'Married', 'Dependents', 'Education', 'Self_Employed', 'Property_Area',
                'TotalIncome', 'IncomePerPerson']

X = df[feature_cols]
y = df['LoanAmount']

print(f"   Target range: ${y.min():,.0f} - ${y.max():,.0f}")
print(f"   Average loan: ${y.mean():,.0f}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"\n7. Training set: {len(X_train)} samples")
print(f"   Test set: {len(X_test)} samples")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
print("   Features scaled")

# Train model
print("\n8. Training Random Forest model...")
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)
model.fit(X_train_scaled, y_train)
print("   Model training complete!")

# Evaluate
print("\n9. Model Evaluation:")
y_test_pred = model.predict(X_test_scaled)
test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
test_r2 = r2_score(y_test, y_test_pred)

print(f"   Test RMSE: ${test_rmse:,.2f}")
print(f"   Test R² Score: {test_r2:.4f}")

# Save model files
print("\n10. Saving model files...")
os.makedirs('models', exist_ok=True)

joblib.dump(model, 'models/best_loan_model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
joblib.dump(label_encoders, 'models/label_encoders.pkl')

print("   ✅ Model saved to: models/best_loan_model.pkl")
print("   ✅ Scaler saved to: models/scaler.pkl")
print("   ✅ Label encoders saved to: models/label_encoders.pkl")

# Test prediction
print("\n11. Testing prediction...")

def predict_loan(applicant_income, coapplicant_income, credit_history, 
                 loan_term, gender, married, dependents, education, 
                 self_employed, property_area):
    
    gender_val = 1 if gender == 'Male' else 0
    married_val = 1 if married == 'Yes' else 0
    education_val = 1 if education == 'Graduate' else 0
    self_employed_val = 1 if self_employed == 'Yes' else 0
    property_map = {'Urban': 2, 'Semiurban': 1, 'Rural': 0}
    property_val = property_map[property_area]
    
    total_income = applicant_income + coapplicant_income
    income_per_person = total_income / (dependents + 1)
    
    input_data = np.array([[
        applicant_income, coapplicant_income, credit_history, loan_term,
        gender_val, married_val, dependents, education_val, 
        self_employed_val, property_val, total_income, income_per_person
    ]])
    
    input_scaled = scaler.transform(input_data)
    prediction = model.predict(input_scaled)[0]
    return prediction

# Test
test_amount = predict_loan(
    applicant_income=5000, coapplicant_income=2000, credit_history=1,
    loan_term=360, gender='Male', married='Yes', dependents=2,
    education='Graduate', self_employed='No', property_area='Urban'
)

print(f"\n   🔮 Sample Prediction:")
print(f"   Income: $5,000 + $2,000 = $7,000")
print(f"   Predicted Loan: ${test_amount:,.2f}")

print("\n" + "="*60)
print("✅ TRAINING COMPLETE!")
print("="*60)
print("\n Run: py app_complete.py")