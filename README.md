# 🤖 AI Revenue Recovery Agent

An AI-powered payment recovery system that automatically analyzes failed payments, predicts recovery probability, selects an appropriate recovery strategy, generates Razorpay Payment Links, and tracks successful payment recovery.

This project was developed as part of the **Razorpay Hiring Challenge – Track 3: AI Revenue Recovery Agent**.

---

## 🎯 Problem Statement

Failed payments can result in significant revenue loss for businesses.

A payment failure may happen because of:

- Bank declined transactions
- Insufficient funds
- Expired cards
- Network errors
- Other payment-related issues

Manually handling every failed payment is inefficient and does not provide a personalized recovery strategy.

The goal of this project is to build an intelligent system that can automatically:

1. Detect failed payments
2. Analyze payment failure information
3. Predict the probability of successful recovery
4. Use AI to recommend a recovery action
5. Validate the action using business policies
6. Generate a Razorpay Payment Link when required
7. Track the retry/payment result
8. Mark the payment as recovered after successful payment

---

## 💡 Solution

The **AI Revenue Recovery Agent** combines Machine Learning, Cohere AI, Razorpay APIs, webhooks, and a backend database to automate the payment recovery lifecycle.

The system follows this flow:

```text
Customer Payment
       ↓
Payment Failure
       ↓
Razorpay Webhook
       ↓
ML Recovery Prediction
       ↓
Cohere AI Analysis
       ↓
Recovery Strategy
       ↓
Policy Validation
       ↓
Razorpay Payment Link
       ↓
Customer Retries Payment
       ↓
Payment Successful
       ↓
payment_link.paid Webhook
       ↓
Database Update
       ↓
Payment RECOVERED
       ↓
Dashboard Updated
```

---
# 📸 Project Screenshots

## 1. Revenue Recovery Dashboard

The dashboard provides an overview of recovered revenue, failed payments, recovery rate, and recent payment recovery activities.

<p align="center">
  <img src="screenshots/01-dashboard.png" alt="Revenue Recovery Dashboard" width="90%">
</p>

---

## 2. Failed Payment

When a payment fails, Razorpay sends the payment failure event to the backend through the webhook.

<p align="center">
  <img src="screenshots/02-failed-payment.png" alt="Failed Payment" width="48%">
  <img src="screenshots/03-failed-payment.png" alt="Failed Payment Webhook" width="48%">
</p>

---

## 3. AI-Based Payment Analysis

The failed payment is analyzed using the Machine Learning recovery prediction model and Cohere AI to determine the most appropriate recovery strategy.

<p align="center">
  <img src="screenshots/04-ai-analysis.png" alt="AI Payment Analysis" width="90%">
</p>

---

## 4. Recovery Payment Link

Based on the AI decision and policy validation, the system can generate a Razorpay Payment Link for payment recovery.

<p align="center">
  <img src="screenshots/05-recovery-link.png" alt="Razorpay Recovery Payment Link" width="90%">
</p>

---

## 5. Successful Payment

The customer retries the failed payment using the generated Razorpay Payment Link.

<p align="center">
  <img src="screenshots/06-payment-success.png" alt="Successful Payment" width="90%">
</p>

---

## 6. Payment Recovered

After successful payment, Razorpay sends the `payment_link.paid` webhook and the system updates the payment status to `RECOVERED`.

<p align="center">
  <img src="screenshots/07-recovered-dashboard.png" alt="Recovered Payment Dashboard" width="48%">
  <img src="screenshots/08-recovered-dashboard.png" alt="Recovered Payment" width="48%">
</p>

---

## 🚀 Key Features

### 💳 Payment Failure Detection

The system receives payment failure events through Razorpay webhooks.

### 🧠 Machine Learning Prediction

A trained Machine Learning model analyzes payment-related information and predicts the likelihood of recovery.

### 🤖 Cohere AI Analysis

Cohere AI is used to analyze the payment failure context and provide an intelligent recovery recommendation.

The AI considers information such as:

- Failure reason
- Payment method
- Recovery probability
- Customer/payment context

### 📋 Policy Engine

Before executing an AI recommendation, the system validates the action against predefined business policies.

### 🔗 Automatic Payment Link Generation

For suitable recovery cases, the system generates a Razorpay Payment Link that can be used by the customer to retry the payment.

### 🔔 Razorpay Webhooks

The system handles payment events such as:

```text
payment.failed
payment_link.paid
```

### 📊 Recovery Dashboard

The dashboard displays:

- Total recovered revenue
- Failed payments
- Recovered payments
- Recovery rate
- Recent payment recovery activities
- ML recovery probability
- AI action
- Final recovery action
- Payment status

---

# 🧠 Machine Learning Model

The project includes a Machine Learning based recovery prediction component.

## Training Process

The model is trained using a payment recovery dataset containing payment-related features and recovery outcomes.

The training workflow is:

```text
Payment Recovery Dataset
          ↓
Data Preparation
          ↓
Feature Processing
          ↓
Model Training
          ↓
Model Evaluation
          ↓
Trained Recovery Model
          ↓
Model Serialization
          ↓
recovery_model.joblib
```

The trained model is saved using **Joblib** and loaded by the backend when a failed payment needs to be analyzed.

### Prediction

When a payment fails, the backend sends the relevant payment information to the trained model.

The model returns a recovery probability which is used as one of the inputs for the recovery decision.

Example:

```text
Recovery Probability: 89.83%
Prediction: RECOVERABLE
```

---

# 🤖 Cohere AI Integration

After the Machine Learning prediction, the system uses Cohere AI for higher-level reasoning.

The AI receives the relevant payment context and determines an appropriate recovery strategy.

Example:

```text
Payment Failure
       ↓
ML Recovery Probability
       ↓
Cohere AI Analysis
       ↓
Recommended Recovery Action
```

Possible recovery actions include:

```text
PAYMENT_LINK
SEND_REMINDER
UPDATE_PAYMENT_METHOD
RETRY_LATER
ESCALATE
```

The AI also provides:

- Recommended action
- Confidence
- Reasoning/diagnosis

This makes the recovery system more intelligent than relying only on a fixed rule-based approach.

---

# 🔄 Complete Project Flow

## 1. Payment Failure

A test payment is initiated through Razorpay Test Mode.

The payment is intentionally failed.

Razorpay sends the failure event to the backend.

```text
Customer
   ↓
Razorpay Payment
   ↓
Payment Failed
   ↓
payment.failed Webhook
```

---

## 2. Webhook Detection

The backend receives the Razorpay webhook and verifies the webhook signature.

```text
Razorpay
   ↓
Webhook
   ↓
Signature Verification
   ↓
Valid Event
```

This prevents unauthorized webhook requests from being processed.

---

## 3. ML Prediction

The failed payment is passed to the trained recovery prediction model.

The model calculates the probability that the payment can be recovered.

Example:

```text
Recovery Probability: 89.83%
Prediction: RECOVERABLE
```

---

## 4. Cohere AI Analysis

The payment information and ML prediction are then used by Cohere AI.

The AI determines the most suitable recovery action.

Example:

```text
Diagnosis:
Bank declined payment for a high-value customer.

Recommended Action:
PAYMENT_LINK

Confidence:
89.83%
```

---

## 5. Policy Validation

The recommended action is passed through the policy engine.

```text
AI Recommendation
       ↓
Policy Engine
       ↓
Allowed / Not Allowed
```

Only an allowed action is executed.

---

## 6. Recovery Payment Link

If the selected recovery strategy is `PAYMENT_LINK`, the system creates a Razorpay Payment Link.

```text
AI Decision
     ↓
Policy Validation
     ↓
PAYMENT_LINK
     ↓
Razorpay Payment Link
```

The customer can then use the generated link to retry the payment.

---

## 7. Successful Payment

The customer retries the payment using the generated Razorpay Payment Link.

After a successful payment, Razorpay generates the:

```text
payment_link.paid
```

webhook event.

---

## 8. Payment Recovery

The backend receives the successful payment event.

The corresponding payment record is updated:

```text
Status:
RECOVERED

Recovered Amount:
₹500
```

The dashboard is then updated with the latest recovery information.

---

# 📊 Dashboard

The dashboard provides a centralized view of the payment recovery system.

It displays:

- Total Recovered Revenue
- Failed Payments
- Recovered Payments
- Recovery Rate
- Recent Payment Recovery
- Payment ID
- Amount
- Payment Method
- Failure Reason
- ML Probability
- AI Action
- Final Action
- Status

---

# 🛠️ Technology Stack

## Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite

## Artificial Intelligence

- Machine Learning
- Cohere AI
- Joblib

## Payment Integration

- Razorpay Test Mode
- Razorpay Payment Links
- Razorpay Webhooks

## Frontend

- HTML
- CSS
- JavaScript

## Development Tools

- VS Code
- Git
- GitHub
- Uvicorn

---

# 📁 Project Structure

```text
AI-Revenue-Recovery-Agent/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── ai_service.py
│   ├── policy_engine.py
│   ├── razorpay_service.py
│   ├── webhook.py
│   ├── test_ai_service.py
│   ├── test_cohere.py
│   ├── test_policy.py
│   └── test_razorpay.py
│
├── ml/
│   ├── dataset/
│   │   └── revenue_recovery_dataset_20000.csv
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
```

---

# 🧪 Testing

The project can be tested using **Razorpay Test Mode**.

A complete test scenario is:

```text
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
Customer Retries Payment
        ↓
Payment Successful
        ↓
payment_link.paid Webhook
        ↓
Payment RECOVERED
```

The terminal logs provide visibility into the complete recovery process.

---



# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/ayushtiwari1526/Razorpat-Track-3-AI-Revenue-Recovery-Agent.git
cd Razorpat-Track-3-AI-Revenue-Recovery-Agent
```

> Note: The GitHub repository name contains `Razorpat` due to the repository name chosen during creation. The project itself is built for Razorpay.

---

## 2. Create Virtual Environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔐 Environment Variables

Create a `.env` file in the project root.

Use `.env.example` as a reference.

Example:

```env
COHERE_API_KEY=your_cohere_api_key

RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret

RAZORPAY_WEBHOOK_SECRET=your_razorpay_webhook_secret
```

### ⚠️ Security

Never commit your actual `.env` file or API keys to GitHub.

The `.gitignore` file is configured to prevent sensitive files from being uploaded.

---

# ▶️ Run the Application

Start the FastAPI server using:

```bash
uvicorn backend.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

Open the dashboard:

```text
http://127.0.0.1:8000/dashboard
```

Open the test payment page:

```text
http://127.0.0.1:8000/test-payment
```

---

# 🔗 Webhook Flow

For local testing, the Razorpay webhook must be configured to reach the local backend through an appropriate public webhook endpoint/tunnel.

The webhook endpoint used by the project is:

```text
POST /webhook/razorpay
```

The backend verifies the Razorpay webhook signature before processing the event.

---

# 📈 Recovery Metrics

The dashboard calculates recovery metrics including:

```text
Total Recovered Revenue
Failed Payments
Recovered Payments
Recovery Rate
```

The system also tracks payment-level recovery information such as:

```text
Recovery Probability
AI Action
Final Action
Recovery Status
Recovered Amount
Recovered At
```

---

# 🔒 Security Considerations

The project includes several security considerations:

- Razorpay webhook signature verification
- API credentials stored through environment variables
- `.env` excluded from Git
- Test Mode used for payment testing
- Database records maintained for payment tracking

---

# 🔮 Future Improvements

Possible future improvements include:

- Customer-level recovery history
- Email/SMS/WhatsApp recovery notifications
- Advanced customer segmentation
- More ML features and model experimentation
- Automated retry scheduling
- Recovery strategy A/B testing
- Production-grade authentication
- Role-based dashboard access
- Cloud database integration
- Advanced analytics and reporting
- Real-time recovery notifications

---

# 🎥 Demonstration

The project was demonstrated using Razorpay Test Mode with the following scenario:

```text
Failed Payment
      ↓
Webhook Detection
      ↓
ML Prediction
      ↓
Cohere AI Analysis
      ↓
Recovery Decision
      ↓
Payment Link Generation
      ↓
Customer Retry
      ↓
Successful Payment
      ↓
payment_link.paid
      ↓
Payment RECOVERED
```

The complete working demonstration shows how an initially failed payment can move through the AI-powered recovery pipeline and finally become a recovered payment.

---

# 📌 Project Highlights

This project demonstrates the integration of:

**Machine Learning + Generative AI + Payment Gateway + Webhooks + Policy Engine + Database + Dashboard**

It combines predictive analysis with AI-based reasoning to automate the payment recovery lifecycle.

---

# 👨‍💻 Author

**Ayush Tiwari**

B.Tech Computer Science Engineering Student

Interested in:

- Java
- Python
- Backend Development
- AI/ML
- Payment Systems
- Full Stack Development

---

# 🏫 Academic / Training Context

This project was developed as a major project for the **Razorpay Hiring Challenge – Track 3: AI Revenue Recovery Agent**, with the project work carried out as part of the academic/training environment.

---

# ⚠️ Disclaimer

This project uses **Razorpay Test Mode** for demonstration and testing purposes.

It is not intended to process real customer payments or production financial transactions without appropriate security, compliance, infrastructure, and authorization.

---

## ⭐ If you found this project interesting

Feel free to explore the repository and the implementation of the AI-powered payment recovery workflow.