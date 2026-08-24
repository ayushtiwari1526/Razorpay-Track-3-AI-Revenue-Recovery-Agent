from policy_engine import validate_action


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


ai_result = {
    "diagnosis": "Customer has insufficient funds.",
    "recommended_action": "SEND_REMINDER",
    "confidence": 0.87,
    "reason": "Customer has good payment history."
}


recovery_probability = 0.8769


result = validate_action(
    payment,
    ai_result,
    recovery_probability
)


print("\n============================")
print("POLICY ENGINE")
print("============================")

print("AI Recommended Action:")
print(ai_result["recommended_action"])

print("\nFinal Action:")
print(result["final_action"])

print("\nAllowed:")
print(result["allowed"])

print("\nReason:")
print(result["reason"])