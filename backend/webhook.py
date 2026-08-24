from backend.database import SessionLocal
from backend.models import Payment
from datetime import datetime

import os
import json
import hmac
import hashlib

import joblib
import pandas as pd

from fastapi import APIRouter, Request, Header, HTTPException
from dotenv import load_dotenv

from backend.ai_service import analyze_payment
from backend.policy_engine import validate_action
from backend.razorpay_service import create_payment_link


# =========================================================
# ENVIRONMENT
# =========================================================

load_dotenv()

router = APIRouter()

WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET")
print("WEBHOOK SECRET LOADED:", bool(WEBHOOK_SECRET))
print("WEBHOOK SECRET LENGTH:", len(WEBHOOK_SECRET) if WEBHOOK_SECRET else 0)

if not WEBHOOK_SECRET:
    raise ValueError(
        "RAZORPAY_WEBHOOK_SECRET not found in .env"
    )


# =========================================================
# LOAD ML MODEL
# =========================================================

model = joblib.load(
    "ml/recovery_model.joblib"
)


# =========================================================
# DUPLICATE PROTECTION
# =========================================================

# Testing/demo ke liye.
# Same payment ko baar-baar process hone se rokega.



# =========================================================
# FAILURE REASON MAPPER
# =========================================================

def map_failure_reason(
    error_description,
    error_reason
):

    text = (
        f"{error_description} {error_reason}"
    ).lower()


    if "insufficient" in text:
        return "insufficient_funds"


    if (
        "declined by the bank" in text
        or "bank decline" in text
        or "bank declined" in text
    ):
        return "bank_declined"


    if "expired" in text:
        return "card_expired"


    if "limit" in text:
        return "limit_exceeded"


    if "network" in text:
        return "network_error"


    if "upi" in text:
        return "upi_failure"


    # Safe default
    return "bank_declined"


# =========================================================
# BUILD PAYMENT DATA FOR ML
# =========================================================

def build_payment_context(payment_entity):

    amount = (
        payment_entity.get(
            "amount",
            0
        ) / 100
    )


    payment_method = payment_entity.get(
        "method",
        "unknown"
    )


    error_description = payment_entity.get(
        "error_description",
        ""
    )


    error_reason = payment_entity.get(
        "error_reason",
        ""
    )


    failure_reason = map_failure_reason(
        error_description,
        error_reason
    )


    # -----------------------------------------------------
    # DEMO CUSTOMER DATA
    #
    # Production mein ye values database/CRM se aayengi.
    # -----------------------------------------------------

    payment = {

        "amount": amount,

        "payment_method":
            payment_method,

        "failure_reason":
            failure_reason,

        "previous_failures":
            1,

        "retry_count":
            0,

        "customer_age_days":
            500,

        "successful_payments":
            20,

        "customer_total_spend":
            75000,

        "subscription_active":
            1,

        "days_overdue":
            0,

        "customer_value":
            "high",

        "payment_hour":
            14,

        "weekend":
            0,

        "previous_recovery":
            1
    }


    return payment


# =========================================================
# RAZORPAY WEBHOOK
# =========================================================

@router.post("/webhook/razorpay")
async def razorpay_webhook(

    request: Request,

    x_razorpay_signature:
        str = Header(None)
):


    # =====================================================
    # 1. GET RAW BODY
    # =====================================================

    body = await request.body()
    print("========== WEBHOOK DEBUG ==========")
    print("Signature received:", bool(x_razorpay_signature))
    print("Body length:", len(body))
    print("===================================")
    


    # =====================================================
    # 2. CHECK SIGNATURE
    # =====================================================

    if not x_razorpay_signature:

        raise HTTPException(
            status_code=400,
            detail="Missing Razorpay signature"
        )


    expected_signature = hmac.new(

        WEBHOOK_SECRET.encode(),

        body,

        hashlib.sha256

    ).hexdigest()
    print("========== SIGNATURE CHECK ==========")
    print("Signature received:", bool(x_razorpay_signature))
    print("Expected:", expected_signature)
    print("Received:", x_razorpay_signature)
    print(
        "MATCH:",
        hmac.compare_digest(
            expected_signature,
            x_razorpay_signature
        )
    )
    print("====================================")

    if not hmac.compare_digest(
        expected_signature,
        x_razorpay_signature
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid webhook signature"
        )
    


    # =====================================================
    # 3. PARSE JSON
    # =====================================================

    try:

        event = json.loads(body)

    except json.JSONDecodeError:

        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )


    event_name = event.get(
        "event"
    )
    print("========== EVENT DEBUG ==========")
    print("EVENT NAME:", event_name)
    print("=================================")
    event_id = event.get("id")
    print("EVENT ID:", event_id)

    # if not event_id:
    #     raise HTTPException(
    #         status_code=400,
    #         detail="Missing Razorpay event ID"
    #     )


    # =====================================================
    # 4. BASIC LOG
    # =====================================================

    print("\n")
    print("==========================================")
    print("       AI REVENUE RECOVERY AGENT")
    print("==========================================")

    print(
        "Event:",
        event_name
    )


    # =====================================================
    # PAYMENT FAILED
    # =====================================================

    if event_name == "payment.failed":


        payment_entity = (

            event
            .get("payload", {})
            .get("payment", {})
            .get("entity", {})

        )


        payment_id = payment_entity.get(
            "id"
        )


        # -------------------------------------------------
        # DUPLICATE PAYMENT PROTECTION
        # -------------------------------------------------
        # -------------------------------------------------
        # DUPLICATE PAYMENT PROTECTION
        # -------------------------------------------------

        if event_id:

            db = SessionLocal()

            try:

                existing_payment = (
                    db.query(Payment)
                    .filter(
                        Payment.webhook_event_id == event_id
                    )
                    .first()
                )

                if existing_payment:

                    print("\n⚠️ DUPLICATE WEBHOOK IGNORED")
                    print("Event ID:", event_id)

                    return {
                        "status": "duplicate_ignored",
                        "event": event_name,
                        "payment_id": payment_id
                    }

            finally:

                db.close()

        else:

            print(
                "⚠️ EVENT ID MISSING - "
                "SKIPPING DUPLICATE CHECK"
            )


        # =================================================
        # BUILD PAYMENT CONTEXT
        # =================================================

        payment = build_payment_context(
            payment_entity
        )


        print("\nPayment ID:")

        print(
            payment_id
        )


        print("\nAmount:")

        print(
            f"₹{payment['amount']}"
        )


        print("\nPayment Method:")

        print(
            payment["payment_method"]
        )


        print("\nFailure Reason:")

        print(
            payment["failure_reason"]
        )


        # =================================================
        # ML PREDICTION
        # =================================================

        print("\n")
        print("------------------------------------------")
        print("ML PREDICTION")
        print("------------------------------------------")


        payment_data = pd.DataFrame(
            [payment]
        )


        try:

            prediction = model.predict(
                payment_data
            )[0]


            recovery_probability = float(

                model.predict_proba(
                    payment_data
                )[0][1]

            )

        except Exception as e:

            print(
                "❌ ML ERROR:",
                str(e)
            )

            return {

                "status":
                    "ml_error",

                "event":
                    event_name,

                "payment_id":
                    payment_id

            }


        print(

            "Recovery Probability:",

            f"{recovery_probability:.2%}"

        )


        print(

            "Prediction:",

            (
                "RECOVERABLE"
                if prediction == 1
                else "NOT RECOVERABLE"
            )

        )


        # =================================================
        # COHERE AI
        # =================================================

        print("\n")
        print("------------------------------------------")
        print("COHERE AI")
        print("------------------------------------------")


        try:

            ai_result = analyze_payment(

                payment,

                recovery_probability

            )

        except Exception as e:

            print(
                "❌ COHERE ERROR:",
                str(e)
            )

            return {

                "status":
                    "ai_error",

                "event":
                    event_name,

                "payment_id":
                    payment_id

            }


        print(

            "Diagnosis:",

            ai_result["diagnosis"]

        )


        print(

            "Recommended Action:",

            ai_result["recommended_action"]

        )


        print(

            "Confidence:",

            ai_result["confidence"]

        )


        print(

            "Reason:",

            ai_result["reason"]

        )


        # =================================================
        # POLICY ENGINE
        # =================================================

        print("\n")
        print("------------------------------------------")
        print("POLICY ENGINE")
        print("------------------------------------------")


        policy_result = validate_action(

            payment,

            ai_result,

            recovery_probability

        )
        db = SessionLocal()

        try:

            db_payment = Payment(
                payment_id=payment_id,
                webhook_event_id=event_id,
                amount=payment["amount"],
                payment_method=payment["payment_method"],
                failure_reason=payment["failure_reason"],

                recovery_probability=recovery_probability,

                prediction=(
                    "RECOVERABLE"
                    if prediction == 1
                    else "NOT RECOVERABLE"
                ),

                ai_action=ai_result["recommended_action"],
                ai_confidence=ai_result["confidence"],
                ai_reason=ai_result["reason"],

                final_action=policy_result["final_action"],
                policy_allowed=policy_result["allowed"],
                policy_reason=policy_result["reason"],

                status="FAILED"
            )

            db.add(db_payment)
            db.commit()
            db.refresh(db_payment)

            print("💾 PAYMENT SAVED TO DATABASE")

        except Exception as e:

            db.rollback()

            print(
                "❌ DATABASE ERROR:",
                str(e)
            )

        finally:

            db.close()


        print(

            "Final Action:",

            policy_result["final_action"]

        )


        print(

            "Allowed:",

            policy_result["allowed"]

        )


        print(

            "Reason:",

            policy_result["reason"]

        )


        # =================================================
        # RAZORPAY RECOVERY ACTION
        # =================================================

        recovery_link = None


        if (

            policy_result["allowed"]

            and

            policy_result["final_action"]
            == "PAYMENT_LINK"

        ):


            print("\n")
            print("------------------------------------------")
            print("RAZORPAY RECOVERY ACTION")
            print("------------------------------------------")


            reference_id = (

                "RECOVERY_"
                + str(payment_id)

            )


            try:

                recovery_link = (
                    create_payment_link(

                        amount=
                            payment["amount"],

                        reference_id=
                            reference_id

                    )
                )
                db = SessionLocal()

                try:

                    db_payment = (
                        db.query(Payment)
                        .filter(
                            Payment.payment_id == payment_id
                        )
                        .first()
                    )

                    if db_payment:

                        db_payment.payment_link_id = (
                            recovery_link["payment_link_id"]
                        )

                        db_payment.payment_link = (
                            recovery_link["payment_link"]
                        )

                        db_payment.status = "RECOVERY_LINK_CREATED"

                        db.commit()
                        db.refresh(db_payment)

                        print(
                            "💾 RECOVERY LINK SAVED TO DATABASE"
                        )

                finally:

                    db.close()


                print(

                    "Payment Link ID:",

                    recovery_link[
                        "payment_link_id"
                    ]

                )


                print(

                    "Payment Link:",

                    recovery_link[
                        "payment_link"
                    ]

                )


                print(

                    "Amount:",

                    f"₹{payment['amount']}"

                )


                print(
                    "💰 RECOVERY LINK GENERATED"
                )


            except Exception as e:

                print("\n")
                print(
                    "❌ RAZORPAY PAYMENT LINK ERROR"
                )

                print(
                    "Error:",
                    str(e)
                )

                # Do not create another link
                # for this same payment.
                recovery_link = None


        else:

            print("\n")
            print("------------------------------------------")
            print("NO PAYMENT LINK CREATED")
            print("------------------------------------------")

            print(
                "Final Action:",
                policy_result["final_action"]
            )

            print(
                "Allowed:",
                policy_result["allowed"]
            )


        # =================================================
        # FINAL RESULT
        # =================================================

        print("\n")
        print("==========================================")
        print("WEBHOOK PROCESSING COMPLETED")
        print("==========================================")


        return {

            "status":
                "received",

            "event":
                event_name,

            "payment_id":
                payment_id,

            "recovery_probability":
                round(
                    recovery_probability,
                    4
                ),

            "ai_action":
                ai_result[
                    "recommended_action"
                ],

            "final_action":
                policy_result[
                    "final_action"
                ],

            "allowed":
                policy_result[
                    "allowed"
                ],

            "payment_link":
                (
                    recovery_link[
                        "payment_link"
                    ]

                    if recovery_link

                    else None
                )

        }


    # =====================================================
    # PAYMENT LINK PAID
    # =====================================================

    elif event_name == "payment_link.paid":

        print("\n")
        print("==========================================")
        print("💰 PAYMENT LINK PAID EVENT")
        print("==========================================")

        try:

            payment_link = (
                event
                .get("payload", {})
                .get("payment_link", {})
                .get("entity", {})
            )

            payment_link_id = payment_link.get("id")

            amount = payment_link.get("amount", 0)

            if amount:
                amount = float(amount) / 100
            else:
                amount = 0.0

            status = payment_link.get("status")

            print("Payment Link ID:", payment_link_id)
            print("Amount:", f"₹{amount}")
            print("Status:", status)

            if not payment_link_id:
                print("⚠️ Payment Link ID missing")

                return {
                    "status": "received",
                    "event": event_name,
                    "message": "Payment Link ID missing"
                }

            db = SessionLocal()

            try:

                db_payment = (
                    db.query(Payment)
                    .filter(
                        Payment.payment_link_id == payment_link_id
                    )
                    .first()
                )

                if db_payment:
                    db_payment.webhook = event_name

                    if db_payment.status != "RECOVERED":

                        db_payment.status = "RECOVERED"
                        db_payment.recovered_amount = amount
                        db_payment.recovered_at = datetime.utcnow()

                        db.commit()
                        db.refresh(db_payment)

                        print("==========================================")
                        print("💰 PAYMENT RECOVERED")
                        print("==========================================")

                        print(
                            "Payment ID:",
                            db_payment.payment_id
                        )

                        print(
                            "Recovered Amount:",
                            f"₹{amount}"
                        )

                        print("Status: RECOVERED")
                        print("💰 REVENUE RECOVERED!")

                    else:
                        print("⚠️ PAYMENT ALREADY RECOVERED")

                else:

                    print(
                        "⚠️ Recovery payment not found in database"
                    )

            finally:

                db.close()

            return {
                "status": "received",
                "event": event_name,
                "payment_link_id": payment_link_id,
                "recovered_amount": amount,
                "payment_status": status
            }

        except Exception as e:

            print("❌ ERROR PROCESSING PAYMENT LINK")
            print("Error:", str(e))

            return {
                "status": "received",
                "event": event_name,
                "message": "Webhook processing failed"
            }

    # =====================================================
    # OTHER EVENTS
    # =====================================================

    else:


        print("\n")
        print(
            "ℹ️ Event received but no action configured:"
        )

        print(
            event_name
        )


        return {

            "status":
                "received",

            "event":
                event_name,

            "message":
                "Event received but no action configured"

        }