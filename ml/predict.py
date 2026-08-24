import pandas as pd
import joblib


# Load trained model
model = joblib.load("ml/recovery_model.joblib")

print("Model loaded successfully!")


# New payment data
payment = pd.DataFrame([{
    "amount": 4999,
    "payment_method": "UPI",
    "failure_reason": "insufficient_funds",
    "previous_failures": 1,
    "retry_count": 0,
    "customer_age_days": 500,
    "successful_payments": 20,
    "customer_total_spend": 75000,
    "subscription_active": 1,
    "days_overdue": 0,
    "customer_value": "high",
    "payment_hour": 14,
    "weekend": 0,
    "previous_recovery": 1
}])


# Prediction
prediction = model.predict(payment)[0]

# Recovery probability
probability = model.predict_proba(payment)[0][1]


print("\n-----------------------------")
print("PAYMENT ANALYSIS")
print("-----------------------------")

print("Amount: ₹4999")
print("Failure Reason: insufficient_funds")

print("\nRecovery Probability:",
      round(probability * 100, 2), "%")


if prediction == 1:
    print("Prediction: RECOVERABLE")
else:
    print("Prediction: NOT RECOVERABLE")