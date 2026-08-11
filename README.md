# 💰 LoanPredict Pro — AI-Powered Loan Amount Prediction System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0%2B-green.svg)](https://flask.palletsprojects.com/)
[![Machine Learning](https://img.shields.io/badge/ML-Random%20Forest-orange.svg)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📌 Overview

**LoanPredict Pro** is a production-ready, full-stack machine learning web application that predicts loan approval amounts based on applicant financial and demographic profiles. Built with Flask and Scikit-learn, it features a complete user management system, real-time ML inference, and professional PDF report generation.

---

## ✨ Features

- 🔐 **User Authentication** — Secure registration and login with password hashing via Werkzeug
- 🤖 **ML Predictions** — Random Forest Regression model achieving **86% R² Score**
- 📊 **Interactive Dashboard** — View prediction statistics and activity history
- 📄 **PDF Report Generation** — Download professional loan assessment reports via ReportLab
- 🕓 **Prediction History** — Persistent tracking of all past predictions per user
- ⭐ **Feedback System** — Users can rate and comment on predictions
- 📱 **Responsive Design** — Works seamlessly on desktop and mobile

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask, Flask-Login |
| Frontend | HTML5, CSS3, Bootstrap 5 |
| ML Framework | Scikit-learn (Random Forest Regressor) |
| Database | SQLite, SQLAlchemy |
| PDF Generation | ReportLab |
| Data Processing | Pandas, NumPy |

---

## 📈 Model Performance

| Metric | Value |
|---|---|
| Algorithm | Random Forest Regressor |
| R² Score | **0.86** |
| RMSE | $15,847 |
| Input Features | 12 parameters |
| Improvement over baseline | ~14% (after feature engineering) |

---

## ⚙️ Installation & Setup

**1. Clone the repository**
```bash
git clone https://github.com/nikita-rathi0506/loan-predictor-pro.git
cd loan-predictor-pro
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Train the model**
```bash
python train_final_model.py
```

**4. Run the application**
```bash
python app_complete.py
```

**5.** Open your browser at `http://127.0.0.1:5000`

> **Default credentials:** Username: `admin` | Password: `admin123`

---

## 📁 Project Structure

```
loan-predictor-pro/
├── app_complete.py          # Main Flask application
├── train_final_model.py     # ML model training script
├── models/                  # Trained model files (.pkl)
├── templates/               # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── predict.html
│   ├── result.html
│   └── history.html
├── datasets/                # Training data
├── static/                  # CSS, JS, assets
├── requirements.txt
└── README.md
```

---

## 🔄 ML Pipeline

```
Raw Data
    ↓
Preprocessing  →  Null handling, encoding, scaling
    ↓
Feature Engineering  →  12 domain-specific features
    ↓
Model Training  →  Random Forest Regressor + cross-validation
    ↓
Inference API  →  Flask REST endpoint
    ↓
Result + PDF Report
```

---

## 🚀 Future Enhancements

- Mobile application (Android / iOS)
- Integration with banking APIs
- Document verification using OCR
- Credit bureau data integration

---

## 👩‍💻 Author

**Nikita Rathee**
- GitHub: [@nikita-rathi0506](https://github.com/nikita-rathi0506)
- LinkedIn: [nikita-rathee-918324346](https://www.linkedin.com/in/nikita-rathee-918324346)
- Email: rathinikki36@gmail.com

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
