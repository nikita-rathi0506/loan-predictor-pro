# app_complete.py - Complete Loan Prediction Website (FIXED)
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import joblib
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import io
import os
import warnings
warnings.filterwarnings('ignore')

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Load ML model
model_loaded = False
model = None
scaler = None

try:
    model = joblib.load('models/best_loan_model.pkl')
    scaler = joblib.load('models/scaler.pkl')
    model_loaded = True
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Model not loaded: {e}")
    print("Please run: py train_fixed.py first")

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin = db.Column(db.Boolean, default=False)
    predictions = db.relationship('Prediction', backref='user', lazy=True)
    feedbacks = db.relationship('Feedback', backref='user', lazy=True)

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    prediction_amount = db.Column(db.Float, nullable=False)
    applicant_income = db.Column(db.Float)
    coapplicant_income = db.Column(db.Float)
    credit_score = db.Column(db.Float)  # Changed from credit_history
    loan_term = db.Column(db.Integer)
    dependents = db.Column(db.Integer)
    property_area = db.Column(db.String(50))
    gender = db.Column(db.String(20))
    married = db.Column(db.String(20))
    education = db.Column(db.String(20))
    self_employed = db.Column(db.String(20))
    predicted_at = db.Column(db.DateTime, default=datetime.utcnow)
    report_generated = db.Column(db.Boolean, default=False)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def predict_credit_score(applicant_income, coapplicant_income, education, self_employed, loan_term):
    """Predict credit score based on financial factors"""
    # Simple credit score prediction model (0-1 scale)
    base_score = 0.7
    # Higher income = better credit
    total_income = applicant_income + coapplicant_income
    if total_income > 10000:
        base_score += 0.15
    elif total_income > 5000:
        base_score += 0.08
    elif total_income > 2000:
        base_score += 0.03
    
    # Graduates have better credit typically
    if education == 'Graduate':
        base_score += 0.05
    
    # Self-employed slightly lower
    if self_employed == 'Yes':
        base_score -= 0.05
    
    # Longer loan terms indicate stability
    if loan_term > 300:
        base_score += 0.03
    
    # Ensure within 0-1 range
    return min(0.95, max(0.3, round(base_score, 2)))

def predict_loan(data):
    """Make prediction using ML model"""
    gender = 1 if data['gender'] == 'Male' else 0
    married = 1 if data['married'] == 'Yes' else 0
    dependents = int(data['dependents']) if data['dependents'] != '3+' else 3
    education = 1 if data['education'] == 'Graduate' else 0
    self_employed = 1 if data['self_employed'] == 'Yes' else 0
    property_map = {'Urban': 2, 'Semiurban': 1, 'Rural': 0}
    property_area = property_map[data['property_area']]
    applicant_income = float(data['applicant_income'])
    coapplicant_income = float(data['coapplicant_income'])
    loan_term = float(data['loan_term'])
    
    # PREDICT credit score instead of asking user
    credit_history = predict_credit_score(
        applicant_income, coapplicant_income, 
        data['education'], data['self_employed'], loan_term
    )
    
    total_income = applicant_income + coapplicant_income
    income_per_person = total_income / (dependents + 1)
    
    input_data = np.array([[
        applicant_income, coapplicant_income, credit_history, loan_term,
        gender, married, dependents, education, self_employed, 
        property_area, total_income, income_per_person
    ]])
    
    input_scaled = scaler.transform(input_data)
    prediction = model.predict(input_scaled)[0]
    
    return round(prediction, 2), total_income, credit_history

def generate_pdf_report(prediction_data):
    """Generate PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, 
                                  textColor=colors.HexColor('#667eea'), alignment=1)
    story.append(Paragraph("Loan Assessment Report", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Applicant Information Table
    data = [
        ['Parameter', 'Value'],
        ['Gender', prediction_data.get('gender', 'N/A')],
        ['Marital Status', prediction_data.get('married', 'N/A')],
        ['Dependents', str(prediction_data.get('dependents', 'N/A'))],
        ['Education', prediction_data.get('education', 'N/A')],
        ['Self Employed', prediction_data.get('self_employed', 'N/A')],
        ['Property Area', prediction_data.get('property_area', 'N/A')],
        ['Applicant Income', f"${prediction_data.get('applicant_income', 0):,.2f}"],
        ['Co-applicant Income', f"${prediction_data.get('coapplicant_income', 0):,.2f}"],
        ['Total Income', f"${prediction_data.get('total_income', 0):,.2f}"],
        ['Credit Score', f"{prediction_data.get('credit_score', 0) * 100:.0f}/100"],
        ['Loan Term', f"{prediction_data.get('loan_term', 360)} months"],
        ['Predicted Loan Amount', f"${prediction_data.get('prediction_amount', 0):,.2f}"]
    ]
    
    table = Table(data, colWidths=[2*inch, 3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(table)
    
    # Recommendations
    story.append(Spacer(1, 12))
    story.append(Paragraph("Recommendations", styles['Heading2']))
    
    credit_score = prediction_data.get('credit_score', 0.5)
    if credit_score > 0.7:
        story.append(Paragraph("✓ Excellent credit score - You qualify for best rates", styles['Normal']))
    elif credit_score > 0.5:
        story.append(Paragraph("✓ Good credit score - Competitive rates available", styles['Normal']))
    else:
        story.append(Paragraph("⚠️ Fair credit score - Consider improving for better rates", styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        user = User(username=username, email=email, password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.predicted_at.desc()).limit(10).all()
    total_predictions = Prediction.query.filter_by(user_id=current_user.id).count()
    avg_loan = db.session.query(db.func.avg(Prediction.prediction_amount)).filter_by(user_id=current_user.id).scalar() or 0
    
    return render_template('dashboard.html', 
                         predictions=predictions,
                         total_predictions=total_predictions,
                         avg_loan=avg_loan)

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    if not model_loaded:
        flash('Model not loaded. Please train the model first.', 'danger')
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        try:
            data = {
                'gender': request.form.get('gender'),
                'married': request.form.get('married'),
                'dependents': request.form.get('dependents'),
                'education': request.form.get('education'),
                'self_employed': request.form.get('self_employed'),
                'property_area': request.form.get('property_area'),
                'applicant_income': request.form.get('applicant_income'),
                'coapplicant_income': request.form.get('coapplicant_income'),
                'loan_term': request.form.get('loan_term')
            }
            
            # Validate required fields
            if not all(data.values()):
                flash('Please fill in all fields', 'danger')
                return render_template('predict.html')
            
            prediction, total_income, credit_score = predict_loan(data)
            
            new_prediction = Prediction(
                user_id=current_user.id,
                prediction_amount=float(prediction),
                applicant_income=float(data['applicant_income']),
                coapplicant_income=float(data['coapplicant_income']),
                credit_score=float(credit_score),
                loan_term=int(data['loan_term']),
                dependents=int(data['dependents']) if data['dependents'] != '3+' else 3,
                property_area=data['property_area'],
                gender=data['gender'],
                married=data['married'],
                education=data['education'],
                self_employed=data['self_employed']
            )
            db.session.add(new_prediction)
            db.session.commit()
            
            # Store in session
            session['last_prediction'] = {
                'id': new_prediction.id,
                'prediction_amount': float(prediction),
                'total_income': float(total_income),
                'credit_score': float(credit_score),
                'gender': data['gender'],
                'married': data['married'],
                'dependents': data['dependents'],
                'education': data['education'],
                'self_employed': data['self_employed'],
                'property_area': data['property_area'],
                'applicant_income': float(data['applicant_income']),
                'coapplicant_income': float(data['coapplicant_income']),
                'loan_term': int(data['loan_term'])
            }
            
            flash(f'Prediction successful! Loan amount: ${prediction:,.2f}', 'success')
            return redirect(url_for('result'))
            
        except Exception as e:
            flash(f'Error making prediction: {str(e)}', 'danger')
            return render_template('predict.html')
    
    return render_template('predict.html')

@app.route('/result')
@login_required
def result():
    prediction_data = session.get('last_prediction')
    if not prediction_data:
        flash('No prediction found. Please make a prediction first.', 'warning')
        return redirect(url_for('predict'))
    
    return render_template('result.html', prediction=prediction_data)

@app.route('/download_report')
@login_required
def download_report():
    prediction_data = session.get('last_prediction')
    if not prediction_data:
        flash('No prediction found. Please make a prediction first.', 'warning')
        return redirect(url_for('predict'))
    
    pdf_buffer = generate_pdf_report(prediction_data)
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"loan_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
        mimetype='application/pdf'
    )

@app.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    predictions = Prediction.query.filter_by(user_id=current_user.id)\
        .order_by(Prediction.predicted_at.desc())\
        .paginate(page=page, per_page=20)
    return render_template('history.html', predictions=predictions)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('home'))

# Create database tables
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created: username='admin', password='admin123'")

if __name__ == '__main__':
    print("="*60)
    print("🏦 LOAN PREDICTION WEBSITE")
    print("="*60)
    print(f"✅ Model loaded: {model_loaded}")
    print("\n🌐 Open your browser and go to: http://127.0.0.1:5000")
    print("🔑 Default login: username='admin', password='admin123'")
    print("⚠️  Press Ctrl+C to stop the server")
    print("="*60)
    app.run(debug=True, host='127.0.0.1', port=5000)