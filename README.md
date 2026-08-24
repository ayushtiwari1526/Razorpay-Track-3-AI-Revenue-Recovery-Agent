# 🤖 AI Revenue Recovery Agent

### Razorpay Hiring Track 3 — Major Project

An AI-powered payment recovery system that analyzes failed payments, predicts the probability of successful recovery, recommends the best recovery action, and generates Razorpay Payment Links for payment recovery.

---

## 🚀 Project Overview

Failed payments can result in significant revenue loss for businesses.

Instead of simply marking a payment as failed, this project uses **Machine Learning and Generative AI** to analyze the failed payment and determine the most suitable recovery strategy.

The system combines:

- Machine Learning
- Cohere AI
- Policy-based decision making
- Razorpay Payment Links
- Razorpay Webhooks
- FastAPI
- SQLAlchemy
- SQLite
- HTML/CSS/JavaScript

The goal is to automate the complete journey from **payment failure to payment recovery**.

---

## 🎯 Problem Statement

When an online payment fails, businesses often need to manually follow up with customers.

A traditional workflow looks like:

```text
Customer Payment
       ↓
Payment Failed
       ↓
Manual Follow-up
       ↓
Customer May or May Not Pay

This can lead to:

Revenue leakage
Delayed recovery
Manual operational effort
Inconsistent recovery decisions

This project attempts to automate that recovery process using AI and payment infrastructure.

💡 Proposed Solution

The AI Revenue Recovery Agent follows an intelligent recovery workflow:

Payment Failed
       ↓
Razorpay Webhook
       ↓
Machine Learning Prediction
       ↓
Cohere AI Analysis
       ↓
Policy Validation
       ↓
Recovery Action
       ↓
Razorpay Payment Link
       ↓
Customer Retries Payment
       ↓
Razorpay Webhook
       ↓
Signature Verification
       ↓
Database Update
       ↓
RECOVERED
       ↓
Dashboard Updated
```

🔄 Project Flow

The complete system works through the following stages:

1. Payment Failure

A customer's payment fails through Razorpay.

2. Webhook Detection

Razorpay sends a payment.failed event to the backend.

3. Machine Learning Prediction

The trained ML model analyzes the failed payment and predicts its recovery probability.

4. Cohere AI Analysis

Cohere AI analyzes the payment context and ML prediction to recommend an appropriate recovery action.

5. Policy Validation

The policy engine validates whether the recommended action is allowed.

6. Recovery Action

If the final action is PAYMENT_LINK, the backend creates a new Razorpay Payment Link.

7. Customer Retry

The customer retries the payment using the generated recovery link.

8. Successful Payment

The customer completes the payment successfully.

9. Webhook Verification

Razorpay sends a payment_link.paid webhook to the backend.

10. Database Update

After successful signature verification, the payment is marked as RECOVERED.

11. Dashboard Update

The recovered amount and recovery metrics are updated on the dashboard.

🔥 Key Features
💳 Razorpay payment integration
❌ Failed payment detection
🧠 ML-based recovery probability prediction
🤖 Cohere AI analysis
🎯 AI-based recovery action recommendation
🛡️ Policy-based action validation
🔗 Automatic Razorpay Payment Link generation
🔔 Razorpay webhook integration
🔐 HMAC-SHA256 webhook signature verification
💾 Payment lifecycle tracking
📊 Recovery dashboard
💰 Recovered revenue tracking
📈 Recovery rate calculation
🧠 Machine Learning Model

The Machine Learning component is responsible for predicting how likely a failed payment is to be recovered.

Model Creation and Training

The model is trained using historical payment-related data containing relevant payment features and recovery outcomes.

The general training workflow is:

Historical Payment Dataset
          ↓
Feature Preparation
          ↓
Model Training
          ↓
Model Validation
          ↓
Trained Model
          ↓
Model Saved using Joblib

The trained model is then loaded by the backend whenever a failed payment needs to be analyzed.

Model Input

The model uses relevant payment-related features such as:

Payment amount
Payment method
Failure reason
Customer/payment characteristics available in the dataset
Model Output

The model produces:

Recovery probability
Recovery prediction

Example:

Recovery Probability: 89.83%
Prediction: RECOVERABLE

The recovery probability represents how likely the system estimates that the failed payment can be successfully recovered.

🤖 Cohere AI

Machine Learning provides the recovery probability, but probability alone is not enough to decide what action should be taken.

Cohere AI is therefore used as the reasoning layer of the system.

The payment context and ML prediction are provided to Cohere.

Cohere generates:

Diagnosis
Recommended Action
Confidence
Reasoning

Example:

Diagnosis:
Payment was declined by the bank.

Recommended Action:
PAYMENT_LINK

Confidence:
89.83%

Reason:
The payment has a high probability of recovery,
so providing a fresh payment link is a suitable action.
🧩 ML + AI Decision Making

The Machine Learning model and Cohere AI have different responsibilities.

Machine Learning

The ML model answers:

How likely is this failed payment to be recovered?

Example:

Recovery Probability = 89.83%
Prediction = RECOVERABLE
Cohere AI

Cohere answers:

What recovery action should be considered and why?

Example:

Recommended Action = PAYMENT_LINK

Therefore:

Payment Data
     ↓
ML Model
     ↓
Recovery Probability
     ↓
Cohere AI
     ↓
Recommendation + Reasoning
🛡️ Policy Engine

The system does not blindly execute an AI recommendation.

A policy layer is placed between AI decision-making and actual execution.

ML Prediction
      ↓
Cohere Recommendation
      ↓
Policy Engine
      ↓
Final Action

The policy engine checks whether the recommended action is allowed according to the defined business rules.

This provides an additional control layer around the AI system and prevents an AI recommendation from being directly executed without validation.

💳 Razorpay Integration

Razorpay is used as the payment infrastructure for the recovery process.

When the final action is:

PAYMENT_LINK

the backend creates a Razorpay Payment Link.

The customer can then use this link to retry the payment.

Recovery Flow
Failed Payment
      ↓
AI Decision
      ↓
PAYMENT_LINK
      ↓
Razorpay Payment Link
      ↓
Customer
      ↓
Successful Payment

The project uses Razorpay Test Mode for demonstration and testing.

🔔 Razorpay Webhooks

Webhooks allow Razorpay to notify the backend when payment events occur.

The project handles events such as:

payment.failed
payment_link.paid
Failed Payment
Razorpay
   ↓
payment.failed
   ↓
FastAPI Webhook
   ↓
ML + Cohere Analysis
   ↓
Recovery Decision
Successful Recovery
Customer Pays
      ↓
Razorpay
      ↓
payment_link.paid
      ↓
FastAPI Webhook
      ↓
Signature Verification
      ↓
Database Update
      ↓
RECOVERED
🔐 Webhook Security

Webhook requests are verified using HMAC-SHA256 signature verification.

The backend:

Receives the raw webhook request body.
Uses the configured Razorpay webhook secret.
Generates the expected signature.
Compares it with the signature received from Razorpay.
Processes the event only when the signatures match.
Webhook Request
       ↓
Raw Request Body
       ↓
HMAC-SHA256
       ↓
Expected Signature
       ↓
Compare with Razorpay Signature
       ↓
Valid
       ↓
Process Event

Invalid signatures are rejected.

📊 Dashboard

The project includes a dashboard for monitoring payment recovery.

The dashboard provides information such as:

Total Recovered Revenue
Failed Payments
Recovered Payments
Pending Recovery
Escalated Payments
Recovery Rate
Payment Status
Recovery Amount
ML Recovery Probability
AI Action
Final Recovery Action
🛠️ Technology Stack
Technology	Purpose
Python	Core programming language
FastAPI	Backend API framework
Machine Learning	Recovery probability prediction
Cohere AI	AI analysis and recommendation
Razorpay	Payment processing and Payment Links
Razorpay Webhooks	Payment event notifications
SQLAlchemy	Database ORM
SQLite	Local database
Joblib	ML model serialization
HTML	Frontend structure
CSS	Frontend styling
JavaScript	Frontend interactions
📁 Project Structure
AI-Revenue-Recovery-Agent/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── ai_service.py
│   ├── policy_engine.py
│   ├── razorpay_service.py
│   └── webhook.py
│
├── ml/
│   ├── dataset/
│   ├── train_model.py
│   ├── predict.py
│   └── recovery_model.joblib
│
├── templates/
│   ├── dashboard.html
│   └── test_payment.html
│
├── screenshots/
│   ├── 01-dashboard.png
│   ├── 02-failed-payment.png
│   ├── 03-failed-payment.png
│   ├── 04-ai-analysis.png
│   ├── 05-recovery-link.png
│   ├── 06-payment-success.png
│   ├── 07-recovered-dashboard.png
│   └── 08-recovered-dashboard.png
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
🧪 Live Demonstration

The project demonstrates the complete payment recovery lifecycle using Razorpay Test Mode.

1. Payment Failure

A test payment is initiated and intentionally failed.

The Razorpay payment.failed webhook is received by the backend.

2. ML Prediction

The failed payment is analyzed by the trained Machine Learning model.

Example:

Recovery Probability: 89.83%
Prediction: RECOVERABLE
3. Cohere AI Analysis

The payment context and ML prediction are analyzed by Cohere AI.

The AI generates a diagnosis, recommended action, confidence, and reasoning.

Example:

Recommended Action: PAYMENT_LINK
4. Recovery Payment Link

Based on the final action, the backend automatically creates a Razorpay Payment Link.

The customer can use this link to retry the payment.

5. Successful Payment

The customer successfully completes the recovery payment.

Razorpay then sends the payment_link.paid webhook to the backend.

6. Payment Recovered

The backend verifies the webhook signature and updates the corresponding payment.

Status: RECOVERED
Recovered Amount: ₹500

The recovered revenue and dashboard metrics are updated automatically.

📸 Project Screenshots
1. Revenue Recovery Dashboard

The dashboard provides an overview of recovered revenue, failed payments, recovery rate, and recent payment recovery activities.

<p align="center"> <img src="screenshots/01-dashboard.png" alt="Revenue Recovery Dashboard" width="90%"> </p>
2. Failed Payment

When a payment fails, the system receives the payment failure event through the Razorpay webhook.

<p align="center"> <img src="screenshots/02-failed-payment.png" alt="Failed Payment" width="48%"> <img src="screenshots/03-failed-payment.png" alt="Razorpay Failed Payment" width="48%"> </p>
3. AI-Based Payment Analysis

The failed payment is analyzed using the ML recovery prediction model and Cohere AI to determine the most appropriate recovery strategy.

<p align="center"> <img src="screenshots/04-ai-analysis.png" alt="AI-Based Payment Analysis" width="90%"> </p>
4. Recovery Payment Link

Based on the AI decision and policy validation, the system can automatically generate a Razorpay Payment Link for recovery.

<p align="center"> <img src="screenshots/05-recovery-link.png" alt="Razorpay Recovery Payment Link" width="90%"> </p>
5. Successful Payment

The customer retries the payment using the generated Razorpay Payment Link.

<p align="center"> <img src="screenshots/06-payment-success.png" alt="Successful Payment" width="90%"> </p>
6. Payment Recovered

After successful payment, Razorpay sends the payment_link.paid webhook and the system updates the payment status to RECOVERED.

<p align="center"> <img src="screenshots/07-recovered-dashboard.png" alt="Payment Recovered Dashboard" width="48%"> <img src="screenshots/08-recovered-dashboard.png" alt="Updated Recovery Dashboard" width="48%"> </p>
🔄 Complete Example

A complete payment recovery scenario:

Customer Payment
       ↓
Payment Failed
       ↓
payment.failed Webhook
       ↓
ML Model
       ↓
Recovery Probability = 89.83%
       ↓
Prediction = RECOVERABLE
       ↓
Cohere AI
       ↓
Recommended Action = PAYMENT_LINK
       ↓
Policy Validation
       ↓
Razorpay Payment Link Created
       ↓
Customer Retries Payment
       ↓
Payment Successful
       ↓
payment_link.paid Webhook
       ↓
HMAC-SHA256 Signature Verification
       ↓
Database Updated
       ↓
Status = RECOVERED
       ↓
Dashboard Updated
⚙️ Installation
1. Clone the Repository
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Revenue-Recovery-Agent
2. Create Virtual Environment
python -m venv venv
Windows
venv\Scripts\activate
Linux / macOS
source venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
🔑 Environment Variables

Create a .env file in the project root.

COHERE_API_KEY=your_cohere_api_key

RAZORPAY_KEY_ID=your_razorpay_test_key_id

RAZORPAY_KEY_SECRET=your_razorpay_test_key_secret

RAZORPAY_WEBHOOK_SECRET=your_razorpay_webhook_secret
⚠️ Security

Never upload the .env file to GitHub.

Only the .env.example file containing placeholder values should be committed.

▶️ Run the Project

Start the FastAPI server:

uvicorn backend.main:app --reload

The application will be available at:

http://127.0.0.1:8000

Open the dashboard using the dashboard route configured in the application.

🧪 Testing

The project can be tested using Razorpay Test Mode.

A complete test scenario is:

Create Test Payment
       ↓
Attempt Payment
       ↓
Payment Failed
       ↓
payment.failed Webhook
       ↓
ML Prediction
       ↓
Cohere Analysis
       ↓
Policy Validation
       ↓
Recovery Payment Link
       ↓
Retry Payment
       ↓
Payment Successful
       ↓
payment_link.paid Webhook
       ↓
Payment RECOVERED
📈 Payment Lifecycle

The system tracks the payment lifecycle through different states.

FAILED
   ↓
PENDING_RECOVERY
   ↓
RECOVERY_LINK_CREATED
   ↓
Customer Pays
   ↓
RECOVERED

Depending on the AI and policy decision, a payment may also be escalated instead of attempting automated recovery.

🔒 Security Considerations
API credentials are stored using environment variables.
.env is excluded from version control.
Razorpay webhook signatures are verified.
HMAC-SHA256 is used for webhook verification.
Razorpay Test Mode is used for demonstration.
Sensitive payment credentials are not included in the repository.
🚀 Future Improvements

Possible future improvements include:

More advanced recovery prediction models
Larger and more diverse payment datasets
Real-time analytics
Customer-specific recovery strategies
Automated notification channels
More granular business policies
Model monitoring and performance tracking
Production-grade database deployment
Advanced agentic recovery workflows
🎓 Project Context

This project was developed as a Major Project for the Razorpay Hiring Track 3.

The project focuses on applying Artificial Intelligence and Machine Learning to a practical fintech problem — automated payment recovery and revenue recovery.

It combines:

Machine Learning
        +
Generative AI
        +
Business Rules
        +
Payment APIs
        +
Webhooks
        +
Backend Engineering

into a single end-to-end workflow.

👨‍💻 Author

Ayush Tiwari

B.Tech Computer Science Engineering
Babu Banarasi Das University, Lucknow

⭐ Project Goal

The goal of the project is to turn failed payments into recoverable revenue through intelligent automation.

Built with Python, Machine Learning, Cohere AI and Razorpay.