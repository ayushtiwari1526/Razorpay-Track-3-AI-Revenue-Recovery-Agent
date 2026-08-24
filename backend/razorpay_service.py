import os
import razorpay
from dotenv import load_dotenv

load_dotenv()

key_id = os.getenv("RAZORPAY_KEY_ID")
key_secret = os.getenv("RAZORPAY_KEY_SECRET")

if not key_id or not key_secret:
    raise ValueError("Razorpay credentials not found in .env")

client = razorpay.Client(
    auth=(key_id, key_secret)
)


def create_payment_link(amount, reference_id):

    data = {
        "amount": int(amount * 100),
        "currency": "INR",
        "description": "Revenue Recovery Payment",
        "reference_id": reference_id,
        "reminder_enable": True
    }

    payment_link = client.payment_link.create(data)

    return {
        "payment_link_id": payment_link["id"],
        "payment_link": payment_link["short_url"],
        "status": payment_link["status"],
        "amount": payment_link["amount"]
    }