# train_model.py - Complete Loan Prediction Model Training
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import warnings
warnings.filterwarnings('ignore')

print("="*50)
print("LOAN AMOUNT PREDICTION MODEL TRAINING")
print("="*50)

# Load dataset
print("\n1. Loading dataset...")
df = pd.read_csv('datasets/train.csv')
print(f"   ✅ Loaded {df.shape[0]} rows and {df.shape[1]} columns")

# Check for missing values
print("\n2. Checking for missing values...")
print(f"   Missing values before cleaning:\n{df.isnull().sum()}")

# Handle missing values
print("\n3. Handling missing values...")
df['Gender'].fillna(df['Gender'].mode()[0], inplace=True)
df['Married'].fillna(df['Married'].mode()[0], inplace=True)
df['Dependents'].fillna(df['Dependents'].mode()[0], inplace=True)
df['Self_Employed'].fillna(df['Self_Employed'].mode()[0], inplace=True)
df['LoanAmount'].fillna(df['LoanAmount'].median(), inplace=True)
df['Loan_Amount_Term'].fillna(df['Loan_Amount_Term'].mode()[0], inplace=True)
df['Credit_History'].fillna(df['Credit_History'].mode()[0], inplace=True)
print("   ✅ Missing values handled")

# Encode categorical variables
print("\n4. Encoding categorical variables...")
categorical_cols = ['Gender', 'Married', 'Dependents', 'Education', 
                    'Self_Employed', 'Property_Area']

label_encoders = {}
for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le
    print(f"   ✅ Encoded {col}: {dict(zip(le.classes_, le.transform(le.classes_)))}")

# Create additional features
print("\n5. Creating additional features...")
df['TotalIncome'] = df['ApplicantIncome'] + df['CoapplicantIncome']
df['IncomePerDependent'] = df['TotalIncome'] / (df['Dependents'].astype(int) + 1)
print("   ✅ Created TotalIncome and IncomePerDependent")

# Prepare features for modeling
print("\n6. Preparing data for modeling...")
feature_cols = ['ApplicantIncome', 'CoapplicantIncome', 'Credit_History', 
                'Loan_Amount_Term', 'Gender', 'Married', 'Dependents', 
                'Education', 'Self_Employed', 'Property_Area', 
                'TotalIncome', 'IncomePerDependent']

X = df[feature_cols]
y = df['LoanAmount']

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"   ✅ Training set: {X_train.shape[0]} samples")
print(f"   ✅ Test set: {X_test.shape[0]} samples")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
print("   ✅ Features scaled")

# Train model
print("\n7. Training Random Forest model...")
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

# Make predictions
print("\n8. Evaluating model...")
y_train_pred = rf_model.predict(X_train_scaled)
y_test_pred = rf_model.predict(X_test_scaled)

# Calculate metrics
train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
train_r2 = r2_score(y_train, y_train_pred)
test_r2 = r2_score(y_test, y_test_pred)

print(f"   📊 Training RMSE: {train_rmse:.2f}")
print(f"   📊 Test RMSE: {test_rmse:.2f}")
print(f"   📊 Training R² Score: {train_r2:.4f}")
print(f"   📊 Test R² Score: {test_r2:.4f}")

# Feature importance
print("\n9. Analyzing feature importance...")
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)

print("\n   Top 5 most important features:")
for i, row in feature_importance.head(5).iterrows():
    print(f"   {i+1}. {row['feature']}: {row['importance']:.4f}")

# Save model and preprocessors
print("\n10. Saving model and preprocessors...")
joblib.dump(rf_model, 'models/best_loan_model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
joblib.dump(label_encoders, 'models/label_encoders.pkl')
print("   ✅ Model saved to: models/best_loan_model.pkl")
print("   ✅ Scaler saved to: models/scaler.pkl")
print("   ✅ Label encoders saved to: models/label_encoders.pkl")

# Create a test prediction
print("\n11. Testing prediction function...")

def predict_loan(applicant_income, coapplicant_income, credit_history, 
                 loan_term, gender, married, dependents, education, 
                 self_employed, property_area):
    """Test prediction function"""
    
    # Map categorical values
    gender_map = {'Male': 1, 'Female': 0}
    married_map = {'Yes': 1, 'No': 0}
    education_map = {'Graduate': 1, 'Not Graduate': 0}
    self_employed_map = {'Yes': 1, 'No': 0}
    property_map = {'Urban': 2, 'Semiurban': 1, 'Rural': 0}
    
    gender_num = gender_map[gender]
    married_num = married_map[married]
    education_num = education_map[education]
    self_employed_num = self_employed_map[self_employed]
    property_num = property_map[property_area]
    
    total_income = applicant_income + coapplicant_income
    income_per_dependent = total_income / (dependents + 1)
    
    # Create input array
    input_data = np.array([[
        applicant_income, coapplicant_income, credit_history, loan_term,
        gender_num, married_num, dependents, education_num, 
        self_employed_num, property_num, total_income, income_per_dependent
    ]])
    
    # Scale and predict
    input_scaled = scaler.transform(input_data)
    prediction = rf_model.predict(input_scaled)[0]
    return prediction

# Test with sample data
sample_prediction = predict_loan(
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

print(f"\n🔮 Sample Prediction:")
print(f"   Customer: Male, Married, 2 dependents, Graduate")
print(f"   Income: $5000 + $2000 (co-applicant)")
print(f"   Credit History: Good, Term: 360 months")
print(f"   💰 Predicted Loan Amount: ${sample_prediction:,.2f}")

print("\n" + "="*50)
print("✅ MODEL TRAINING COMPLETE!")
print("="*50)
print("\nNext steps:")
print("1. Run: streamlit run loan_amount_app.py")
print("2. Open the web app in your browser")
print("3. Enter customer details to get loan predictions")