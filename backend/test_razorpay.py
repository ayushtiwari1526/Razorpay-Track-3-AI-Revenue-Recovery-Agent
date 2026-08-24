
from razorpay_service import create_payment_link


result = create_payment_link(
    amount=4999,
    reference_id="RECOVERY_TEST_001"
)


print("\n============================")
print("RAZORPAY PAYMENT LINK")
print("============================")

print("Payment Link ID:")
print(result["payment_link_id"])

print("\nPayment URL:")
print(result["payment_link"])

print("\nStatus:")
print(result["status"])

print("\nAmount:")
print(result["amount"])