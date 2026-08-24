import os
import json
import cohere
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("COHERE_API_KEY")

if not api_key:
    raise ValueError("COHERE_API_KEY not found in .env")

co = cohere.ClientV2(api_key=api_key)


def analyze_payment(payment, recovery_probability):

    prompt = f"""
You are an AI revenue recovery analyst.

Analyze this failed payment and recommend the most appropriate
recovery action.

Payment information:

Amount: ₹{payment["amount"]}
Payment method: {payment["payment_method"]}
Failure reason: {payment["failure_reason"]}
Previous failures: {payment["previous_failures"]}
Retry count: {payment["retry_count"]}
Customer age: {payment["customer_age_days"]} days
Successful payments: {payment["successful_payments"]}
Customer total spend: ₹{payment["customer_total_spend"]}
Subscription active: {payment["subscription_active"]}
Days overdue: {payment["days_overdue"]}
Customer value: {payment["customer_value"]}
Payment hour: {payment["payment_hour"]}
Weekend: {payment["weekend"]}
Previous recovery: {payment["previous_recovery"]}

ML recovery probability:
{recovery_probability:.2%}

Choose ONLY one recommended action from:

PAYMENT_LINK
RETRY_LATER
UPDATE_PAYMENT_METHOD
SEND_REMINDER
ESCALATE

Generate a JSON object with exactly these fields:
diagnosis
recommended_action
confidence
reason
"""


    response = co.chat(
        model="command-a-plus-05-2026",

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],

        response_format={
            "type": "json_object",
            "schema": {
                "type": "object",

                "properties": {
                    "diagnosis": {
                        "type": "string"
                    },

                    "recommended_action": {
                        "type": "string",
                        "enum": [
                            "PAYMENT_LINK",
                            "RETRY_LATER",
                            "UPDATE_PAYMENT_METHOD",
                            "SEND_REMINDER",
                            "ESCALATE"
                        ]
                    },

                    "confidence": {
                        "type": "number"
                    },

                    "reason": {
                        "type": "string"
                    }
                },

                "required": [
                    "diagnosis",
                    "recommended_action",
                    "confidence",
                    "reason"
                ]
            }
        },

        temperature=0
    )


    # Find text content in Cohere response
    for content in response.message.content:

        if content.type == "text":

            result = json.loads(content.text)

            return result


    raise ValueError("No text response received from Cohere")