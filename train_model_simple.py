# train_model_simple.py - Simplified Loan Prediction Model (No plotting issues)
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import warnings
import os

warnings.filterwarnings('ignore')

print("="*60)
print("LOAN AMOUNT PREDICTION MODEL TRAINING")
print("="*60)

# Load dataset
print("\n1. Loading dataset...")
df = pd.read_csv('datasets/train.csv')
print(f"   ✅ Loaded {df.shape[0]} rows and {df.shape[1]} columns")

# Handle missing values
print("\n2. Handling missing values...")
missing_before = df.isnull().sum().sum()
print(f"   Missing values before: {missing_before}")

df['Gender'].fillna(df['Gender'].mode()[0], inplace=True)
df['Married'].fillna(df['Married'].mode()[0], inplace=True)
df['Dependents'].fillna(df['Dependents'].mode()[0], inplace=True)
df['Self_Employed'].fillna(df['Self_Employed'].mode()[0], inplace=True)
df['LoanAmount'].fillna(df['LoanAmount'].median(), inplace=True)
df['Loan_Amount_Term'].fillna(df['Loan_Amount_Term'].mode()[0], inplace=True)
df['Credit_History'].fillna(df['Credit_History'].mode()[0], inplace=True)

print(f"   ✅ Missing values after: {df.isnull().sum().sum()}")

# Encode categorical variables
print("\n3. Encoding categorical variables...")
categorical_cols = ['Gender', 'Married', 'Dependents', 'Education', 
                    'Self_Employed', 'Property_Area']

label_encoders = {}
for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le
    print(f"   ✅ Encoded {col}")

# Create additional features
print("\n4. Creating additional features...")
df['TotalIncome'] = df['ApplicantIncome'] + df['CoapplicantIncome']
df['IncomePerDependent'] = df['TotalIncome'] / (df['Dependents'].astype(int) + 1)
print("   ✅ Created TotalIncome and IncomePerDependent")

# Prepare features
print("\n5. Preparing data for modeling...")
feature_cols = ['ApplicantIncome', 'CoapplicantIncome', 'Credit_History', 
                'Loan_Amount_Term', 'Gender', 'Married', 'Dependents', 
                'Education', 'Self_Employed', 'Property_Area', 
                'TotalIncome', 'IncomePerDependent']

X = df[feature_cols]
y = df['LoanAmount']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"   ✅ Training: {X_train.shape[0]} samples")
print(f"   ✅ Test: {X_test.shape[0]} samples")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
print("   ✅ Features scaled")

# Train model
print("\n6. Training Random Forest model...")
rf_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train_scaled, y_train)
print("   ✅ Model training complete")

# Evaluate
print("\n7. Evaluating model performance...")
y_train_pred = rf_model.predict(X_train_scaled)
y_test_pred = rf_model.predict(X_test_scaled)

train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
train_r2 = r2_score(y_train, y_train_pred)
test_r2 = r2_score(y_test, y_test_pred)

print(f"\n   📊 Performance Metrics:")
print(f"   {'-'*40}")
print(f"   Training RMSE: ${train_rmse:,.2f}")
print(f"   Test RMSE: ${test_rmse:,.2f}")
print(f"   Training R² Score: {train_r2:.4f}")
print(f"   Test R² Score: {test_r2:.4f}")
print(f"   {'-'*40}")

# Feature importance
print("\n8. Feature importance analysis...")
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)

print("\n   Top 10 most important features:")
for i, (idx, row) in enumerate(feature_importance.head(10).iterrows(), 1):
    print(f"   {i:2d}. {row['feature']:25s}: {row['importance']:.4f}")

# Save model
print("\n9. Saving model and preprocessors...")
os.makedirs('models', exist_ok=True)

joblib.dump(rf_model, 'models/best_loan_model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
joblib.dump(label_encoders, 'models/label_encoders.pkl')
print("   ✅ Model saved to: models/best_loan_model.pkl")
print("   ✅ Scaler saved to: models/scaler.pkl")
print("   ✅ Label encoders saved to: models/label_encoders.pkl")

# Test prediction
print("\n10. Testing prediction function...")

def predict_loan(applicant_income, coapplicant_income, credit_history, 
                 loan_term, gender, married, dependents, education, 
                 self_employed, property_area):
    
    # Map categorical values
    gender_val = 1 if gender == 'Male' else 0
    married_val = 1 if married == 'Yes' else 0
    education_val = 1 if education == 'Graduate' else 0
    self_employed_val = 1 if self_employed == 'Yes' else 0
    property_map = {'Urban': 2, 'Semiurban': 1, 'Rural': 0}
    property_val = property_map[property_area]
    
    total_income = applicant_income + coapplicant_income
    income_per_dependent = total_income / (dependents + 1)
    
    input_data = np.array([[
        applicant_income, coapplicant_income, credit_history, loan_term,
        gender_val, married_val, dependents, education_val, 
        self_employed_val, property_val, total_income, income_per_dependent
    ]])
    
    input_scaled = scaler.transform(input_data)
    prediction = rf_model.predict(input_scaled)[0]
    return prediction

# Test with sample data
test_prediction = predict_loan(
    applicant_income=5000,
    coapplicant_income=2000,
    credit_history=1,
    loan_term=360,
    gender='Male',
    married='Yes',
    dependents=2,
    education='Graduate',
    self_employed='No',
    property_area='Urban'
)

print(f"\n   🔮 Sample Prediction:")
print(f"   Customer: Male, Married, 2 dependents, Graduate")
print(f"   Income: ${5000:,.0f} + ${2000:,.0f} co-applicant")
print(f"   Credit History: Good (1), Term: 360 months")
print(f"   💰 Predicted Loan Amount: ${test_prediction:,.2f}")

print("\n" + "="*60)
print("✅ TRAINING COMPLETE! You can now run the Streamlit app.")
print("="*60)
print("\nTo start the web app, run:")
print("   streamlit run loan_amount_app.py")