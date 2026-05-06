# app.py - Loan Prediction Web App using Flask
from flask import Flask, request, render_template_string, jsonify
import numpy as np
import joblib
from pathlib import Path

app = Flask(__name__)

# Load model files
print("Loading model files...")
try:
    model = joblib.load('models/best_loan_model.pkl')
    scaler = joblib.load('models/scaler.pkl')
    model_loaded = True
    print("✅ Model loaded successfully!")
except Exception as e:
    model_loaded = False
    print(f"❌ Error loading model: {e}")

# HTML template
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Loan Amount Predictor</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #667eea;
            text-align: center;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }
        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }
        .form-group {
            display: flex;
            flex-direction: column;
        }
        label {
            font-weight: bold;
            margin-bottom: 5px;
            color: #333;
        }
        input, select {
            padding: 10px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 10px;
            font-size: 18px;
            cursor: pointer;
            width: 100%;
            margin-top: 20px;
            transition: transform 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
        }
        .result {
            margin-top: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 15px;
            text-align: center;
            display: none;
        }
        .result.show {
            display: block;
            animation: fadeIn 0.5s;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .loan-amount {
            font-size: 48px;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }
        .info-box {
            background: white;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            text-align: left;
        }
        .tips {
            background: #e8f5e9;
            padding: 20px;
            border-radius: 10px;
            margin-top: 30px;
        }
        .tips h3 {
            color: #2e7d32;
            margin-bottom: 10px;
        }
        .tips ul {
            margin-left: 20px;
        }
        .tips li {
            margin: 5px 0;
        }
        @media (max-width: 768px) {
            .form-row {
                grid-template-columns: 1fr;
            }
            .container {
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏦 Loan Amount Prediction App</h1>
        <div class="subtitle">Predict how much loan will be approved based on your profile</div>
        
        <form id="predictionForm">
            <div class="form-row">
                <div class="form-group">
                    <label>👤 Gender</label>
                    <select name="gender" required>
                        <option value="Male">Male</option>
                        <option value="Female">Female</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>💍 Married</label>
                    <select name="married" required>
                        <option value="Yes">Yes</option>
                        <option value="No">No</option>
                    </select>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label>👶 Dependents</label>
                    <select name="dependents" required>
                        <option value="0">0</option>
                        <option value="1">1</option>
                        <option value="2">2</option>
                        <option value="3+">3+</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>🎓 Education</label>
                    <select name="education" required>
                        <option value="Graduate">Graduate</option>
                        <option value="Not Graduate">Not Graduate</option>
                    </select>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label>💼 Self Employed</label>
                    <select name="self_employed" required>
                        <option value="No">No</option>
                        <option value="Yes">Yes</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>🏠 Property Area</label>
                    <select name="property_area" required>
                        <option value="Urban">Urban</option>
                        <option value="Semiurban">Semiurban</option>
                        <option value="Rural">Rural</option>
                    </select>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label>💰 Applicant Income ($)</label>
                    <input type="number" name="applicant_income" value="5000" step="1000" min="0" required>
                </div>
                <div class="form-group">
                    <label>👥 Co-applicant Income ($)</label>
                    <input type="number" name="coapplicant_income" value="2000" step="1000" min="0" required>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label>📅 Loan Term (months)</label>
                    <input type="range" name="loan_term" min="12" max="480" value="360" oninput="this.nextElementSibling.value=this.value" style="width: 100%;">
                    <output style="text-align: center;">360</output>
                </div>
                <div class="form-group">
                    <label>⭐ Credit History</label>
                    <select name="credit_history" required>
                        <option value="1">✅ Good Credit (1.0)</option>
                        <option value="0">❌ Poor Credit (0.0)</option>
                    </select>
                </div>
            </div>
            
            <button type="submit">🔮 Predict Loan Amount</button>
        </form>
        
        <div id="result" class="result">
            <h2>💰 Your Predicted Loan Amount</h2>
            <div id="loanAmount" class="loan-amount"></div>
            <div id="analysis" class="info-box"></div>
        </div>
        
        <div class="tips">
            <h3>💡 Tips to Increase Your Loan Amount</h3>
            <ul>
                <li>✅ Maintain a good credit history (most important factor)</li>
                <li>✅ Increase your income or add a co-applicant</li>
                <li>✅ Reduce number of dependents</li>
                <li>✅ Choose a longer loan term (up to 480 months)</li>
                <li>✅ Apply for property in urban areas</li>
            </ul>
        </div>
    </div>
    
    <script>
        document.getElementById('predictionForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const data = {};
            formData.forEach((value, key) => { data[key] = value; });
            
            const button = e.target.querySelector('button');
            button.textContent = '⏳ Processing...';
            button.disabled = true;
            
            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('loanAmount').innerHTML = '$' + result.predicted_amount.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    document.getElementById('analysis').innerHTML = 
                        '<strong>📊 Analysis:</strong><br>' +
                        '• Total Income: $' + result.total_income.toLocaleString() + '<br>' +
                        '• Credit History: ' + (result.credit_history === 1 ? '✅ Good' : '❌ Poor') + '<br>' +
                        '• Loan Term: ' + data.loan_term + ' months (' + Math.floor(data.loan_term/12) + ' years)<br>' +
                        '• Dependents: ' + data.dependents + '<br><br>' +
                        (result.credit_history === 1 ? 
                            '✅ Good credit history significantly increases your loan eligibility!' : 
                            '⚠️ Poor credit history affects loan amount. Consider improving your credit score.');
                    document.getElementById('result').classList.add('show');
                } else {
                    alert('Error: ' + result.error);
                }
            } catch (error) {
                alert('Network error: ' + error.message);
            } finally {
                button.textContent = '🔮 Predict Loan Amount';
                button.disabled = false;
            }
        });
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    if not model_loaded:
        return """
        <h1>⚠️ Model Not Loaded</h1>
        <p>Please run this command first:</p>
        <code>python train_model_fixed.py</code>
        """
    return render_template_string(HTML)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        
        # Convert form data to numeric values
        gender = 1 if data['gender'] == 'Male' else 0
        married = 1 if data['married'] == 'Yes' else 0
        dependents = int(data['dependents'].replace('+', ''))
        education = 1 if data['education'] == 'Graduate' else 0
        self_employed = 1 if data['self_employed'] == 'Yes' else 0
        property_map = {'Urban': 2, 'Semiurban': 1, 'Rural': 0}
        property_area = property_map[data['property_area']]
        applicant_income = float(data['applicant_income'])
        coapplicant_income = float(data['coapplicant_income'])
        loan_term = float(data['loan_term'])
        credit_history = float(data['credit_history'])
        
        # Calculate derived features
        total_income = applicant_income + coapplicant_income
        income_per_person = total_income / (dependents + 1)
        
        # Prepare input (must match training features exactly)
        input_data = np.array([[
            applicant_income, coapplicant_income, credit_history, loan_term,
            gender, married, dependents, education, self_employed, 
            property_area, total_income, income_per_person
        ]])
        
        # Scale and predict
        input_scaled = scaler.transform(input_data)
        prediction = float(model.predict(input_scaled)[0])
        
        return jsonify({
            'success': True,
            'predicted_amount': round(prediction, 2),
            'total_income': total_income,
            'credit_history': credit_history
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("="*60)
    print("🚀 LOAN PREDICTION WEB APP")
    print("="*60)
    if model_loaded:
        print("✅ Model loaded successfully!")
        print("\n🌐 Open your browser and go to: http://127.0.0.1:5000")
        print("⚠️  Press Ctrl+C to stop the server")
        print("\n" + "="*60)
        app.run(debug=True, host='127.0.0.1', port=5000)
    else:
        print("❌ Model files not found!")
        print("Please run: python train_model_fixed.py")