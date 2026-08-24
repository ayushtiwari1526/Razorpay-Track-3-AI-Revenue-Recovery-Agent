from ai_service import analyze_payment


payment = {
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
}


# This is the probability we already got from XGBoost
recovery_probability = 0.8769


result = analyze_payment(
    payment,
    recovery_probability
)


print("\n==============================")
print("COHERE AI ANALYSIS")
print("==============================")

print("Diagnosis:")
print(result["diagnosis"])

print("\nRecommended Action:")
print(result["recommended_action"])

print("\nConfidence:")
print(result["confidence"])

print("\nReason:")
print(result["reason"])