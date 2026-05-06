from flask import Flask, request, render_template_string
import joblib
import numpy as np
import os

app = Flask(__name__)

# Check if model exists
if os.path.exists('models/best_loan_model.pkl'):
    model = joblib.load('models/best_loan_model.pkl')
    scaler = joblib.load('models/scaler.pkl')
    model_loaded = True
    print("✅ Model loaded successfully!")
else:
    model_loaded = False
    print("❌ Model not found. Please run training first.")

# Simple HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Loan Predictor</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 500px;
            margin: 50px auto;
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        h1 {
            color: #667eea;
            text-align: center;
            margin-bottom: 30px;
        }
        label {
            display: block;
            margin-top: 15px;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }
        input, select {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
            box-sizing: border-box;
        }
        button {
            width: 100%;
            padding: 12px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            margin-top: 20px;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }
        .result {
            margin-top: 20px;
            padding: 15px;
            background: #e8f5e9;
            border-radius: 10px;
            text-align: center;
            display: {% if prediction %}block{% else %}none{% endif %};
        }
        .amount {
            font-size: 28px;
            font-weight: bold;
            color: #667eea;
        }
        .error {
            color: red;
            text-align: center;
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏦 Loan Amount Predictor</h1>
        
        {% if not model_loaded %}
        <div class="error">
            <p>⚠️ Model not loaded!</p>
            <p>Please run: python train_final_model.py</p>
        </div>
        {% endif %}
        
        <form method="POST">
            <label>Gender:</label>
            <select name="gender" required>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
            </select>
            
            <label>Married:</label>
            <select name="married" required>
                <option value="Yes">Yes</option>
                <option value="No">No</option>
            </select>
            
            <label>Dependents:</label>
            <select name="dependents" required>
                <option value="0">0</option>
                <option value="1">1</option>
                <option value="2">2</option>
                <option value="3">3+</option>
            </select>
            
            <label>Education:</label>
            <select name="education" required>
                <option value="Graduate">Graduate</option>
                <option value="Not Graduate">Not Graduate</option>
            </select>
            
            <label>Self Employed:</label>
            <select name="self_employed" required>
                <option value="No">No</option>
                <option value="Yes">Yes</option>
            </select>
            
            <label>Property Area:</label>
            <select name="property_area" required>
                <option value="Urban">Urban</option>
                <option value="Semiurban">Semi-Urban</option>
                <option value="Rural">Rural</option>
            </select>
            
            <label>Applicant Income ($):</label>
            <input type="number" name="applicant_income" value="5000" step="1000" required>
            
            <label>Co-applicant Income ($):</label>
            <input type="number" name="coapplicant_income" value="2000" step="1000">
            
            <label>Loan Term (months):</label>
            <input type="number" name="loan_term" value="360" min="12" max="480" required>
            
            <label>Credit History:</label>
            <select name="credit_history" required>
                <option value="1">Good Credit</option>
                <option value="0">Poor Credit</option>
            </select>
            
            <button type="submit">🔮 Predict Loan Amount</button>
        </form>
        
        {% if prediction %}
        <div class="result">
            <h3>💰 Predicted Loan Amount</h3>
            <div class="amount">${{ "{:,.2f}".format(prediction) }}</div>
        </div>
        {% endif %}
        
        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def home():
    prediction = None
    error = None
    
    if request.method == 'POST':
        if not model_loaded:
            error = "Model not loaded. Please train the model first."
        else:
            try:
                # Get form data
                gender = 1 if request.form['gender'] == 'Male' else 0
                married = 1 if request.form['married'] == 'Yes' else 0
                dependents = int(request.form['dependents'])
                education = 1 if request.form['education'] == 'Graduate' else 0
                self_employed = 1 if request.form['self_employed'] == 'Yes' else 0
                property_map = {'Urban': 2, 'Semiurban': 1, 'Rural': 0}
                property_area = property_map[request.form['property_area']]
                applicant_income = float(request.form['applicant_income'])
                coapplicant_income = float(request.form['coapplicant_income'])
                loan_term = float(request.form['loan_term'])
                credit_history = float(request.form['credit_history'])
                
                # Calculate derived features
                total_income = applicant_income + coapplicant_income
                dependents_int = dependents if dependents > 0 else 1
                income_per_person = total_income / dependents_int
                
                # Prepare input array
                input_data = np.array([[
                    applicant_income, coapplicant_income, credit_history, loan_term,
                    gender, married, dependents, education, self_employed, 
                    property_area, total_income, income_per_person
                ]])
                
                # Scale and predict
                input_scaled = scaler.transform(input_data)
                prediction = float(model.predict(input_scaled)[0])
                
            except Exception as e:
                error = f"Prediction error: {str(e)}"
    
    return render_template_string(HTML_TEMPLATE, 
                                 prediction=prediction, 
                                 error=error,
                                 model_loaded=model_loaded)

if __name__ == '__main__':
    print("="*50)
    print("🚀 LOAN PREDICTOR APP")
    print("="*50)
    print(f"Model loaded: {model_loaded}")
    print("\n🌐 Open your browser and go to: http://127.0.0.1:5000")
    print("⚠️  Press CTRL+C to stop the server")
    print("="*50)
    
    # Try different ports if 5000 is busy
    try:
        app.run(debug=True, host='127.0.0.1', port=5000)
    except:
        print("Port 5000 is busy. Trying port 8080...")
        app.run(debug=True, host='127.0.0.1', port=8080)