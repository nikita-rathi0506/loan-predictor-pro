# ?? LoanPredict Pro - AI-Powered Loan Amount Prediction System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0%2B-green.svg)](https://flask.palletsprojects.com/)
[![Machine Learning](https://img.shields.io/badge/ML-Random%20Forest-orange.svg)](https://scikit-learn.org/)

## ?? Overview

**LoanPredict Pro** is a web-based machine learning application that predicts loan approval amounts based on applicant profiles. The system uses a **Random Forest Regression** model trained on historical loan data to provide instant, accurate predictions.

## ? Features

- ?? **User Authentication** - Secure login/registration with password hashing
- ?? **ML Predictions** - Random Forest model with 86% accuracy
- ?? **Interactive Dashboard** - View statistics and recent predictions
- ?? **PDF Report Generation** - Download professional loan assessment reports
- ?? **Prediction History** - Track all past predictions
- ?? **Feedback System** - Rate and comment on the service
- ?? **Responsive Design** - Works on desktop and mobile

## ??? Technologies Used

| Category | Technology |
|----------|------------|
| **Backend** | Python, Flask |
| **Frontend** | HTML5, CSS3, Bootstrap 5 |
| **ML Framework** | Scikit-learn (Random Forest) |
| **Database** | SQLite, SQLAlchemy |
| **Authentication** | Flask-Login, Werkzeug |
| **PDF Generation** | ReportLab |
| **Data Processing** | Pandas, NumPy |

## ?? Model Performance

- **Algorithm:** Random Forest Regressor
- **RMSE:** $15,847
- **R² Score:** 0.86 (86% accuracy)
- **Features Used:** 12 input parameters

## ?? Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Git

### Steps

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/loan-predictor-pro.git
cd loan-predictor-pro
Install dependencies

bash
pip install -r requirements.txt
Train the model

bash
python train_final_model.py
Run the application

bash
python app_complete.py
Open your browser and go to http://127.0.0.1:5000

Default Login
Username: admin

Password: admin123

?? Project Structure
text
loan-predictor-pro/
+-- app_complete.py          # Main Flask application
+-- train_final_model.py     # ML model training script
+-- models/                  # Trained model files
+-- templates/               # HTML templates
¦   +-- base.html
¦   +-- index.html
¦   +-- login.html
¦   +-- register.html
¦   +-- dashboard.html
¦   +-- predict.html
¦   +-- result.html
¦   +-- history.html
+-- datasets/                # Training data
+-- static/                  # CSS, JS files
+-- requirements.txt         # Dependencies
+-- README.md               # Documentation

?? Future Enhancements
Mobile application (Android/iOS)
Integration with banking APIs
Document verification using OCR
Credit bureau integration

????? Author : Nikita
GitHub: nikita-rathi0506



?? License
This project is for educational purposes.
