import time
from fastapi import Form, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from backend.database import SessionLocal
from backend.models import Payment

from fastapi.templating import Jinja2Templates

from backend.database import engine
from backend.models import Base
from fastapi import FastAPI, Depends, HTTPException, Request
from backend.database import get_db
from backend.models import Payment
from backend.razorpay_service import create_payment_link

from fastapi.responses import HTMLResponse
from pathlib import Path

from fastapi import FastAPI, Depends
from backend.database import get_db
from backend.models import Payment

from fastapi.responses import RedirectResponse
from backend.razorpay_service import create_payment_link


from fastapi import FastAPI
import pandas as pd
import joblib

from backend.ai_service import analyze_payment
from backend.policy_engine import validate_action

from backend.webhook import router as webhook_router

from sqlalchemy import func
from backend.database import SessionLocal
from backend.models import Payment

templates = Jinja2Templates(directory="templates")


app = FastAPI(
    title="AI Revenue Recovery Agent",
    description="AI-powered revenue recovery system",
    version="1.0.0"
)
Base.metadata.create_all(bind=engine)
app.include_router(webhook_router)


# Load ML model
model = joblib.load("ml/recovery_model.joblib")


@app.get("/")
def home():
    return {
        "message": "AI Revenue Recovery Agent is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/predict")
def predict_payment(payment: dict):

    # ==========================================
    # STEP 1: ML PREDICTION
    # ==========================================

    payment_data = pd.DataFrame([payment])

    prediction = model.predict(payment_data)[0]

    recovery_probability = float(
        model.predict_proba(payment_data)[0][1]
    )


    # ==========================================
    # STEP 2: COHERE AI ANALYSIS
    # ==========================================

    ai_result = analyze_payment(
        payment,
        recovery_probability
    )


    # ==========================================
    # STEP 3: POLICY ENGINE
    # ==========================================

    policy_result = validate_action(
        payment,
        ai_result,
        recovery_probability
    )


    # ==========================================
    # FINAL RESPONSE
    # ==========================================

    return {

        "payment": {
            "amount": payment["amount"],
            "payment_method": payment["payment_method"],
            "failure_reason": payment["failure_reason"]
        },

        "ml_prediction": {

            "recovery_probability": round(
                recovery_probability,
                4
            ),

            "recovery_percentage": round(
                recovery_probability * 100,
                2
            ),

            "prediction":
                "RECOVERABLE"
                if prediction == 1
                else "NOT RECOVERABLE"
        },

        "ai_analysis": {

            "diagnosis":
                ai_result["diagnosis"],

            "recommended_action":
                ai_result["recommended_action"],

            "confidence":
                ai_result["confidence"],

            "reason":
                ai_result["reason"]
        },

        "policy_decision": {

            "final_action":
                policy_result["final_action"],

            "allowed":
                policy_result["allowed"],

            "reason":
                policy_result["reason"]
        }
    }


# ==========================================
# DASHBOARD STATS
# ==========================================
@app.get("/dashboard/stats")
def dashboard_stats(db=Depends(get_db)):

    payments = db.query(Payment).all()

    # ------------------------------------------
    # TOTAL RECOVERED REVENUE
    # ------------------------------------------

    total_recovered = sum(
        float(p.recovered_amount or 0)
        for p in payments
        if p.status == "RECOVERED"
    )


    # ------------------------------------------
    # RECOVERED PAYMENTS
    # ------------------------------------------

    recovered_payments = sum(
        1
        for p in payments
        if p.status == "RECOVERED"
    )


    # ------------------------------------------
    # ALL ORIGINAL PAYMENT RECORDS
    #
    # Recovery rate ka denominator total
    # payment records hoga, sirf currently
    # failed payments nahi.
    # ------------------------------------------

    total_payments = len(payments)


    # ------------------------------------------
    # CURRENT FAILED / UNRECOVERED PAYMENTS
    # ------------------------------------------

    failed_payments = sum(
        1
        for p in payments
        if p.status in [
            "FAILED",
            "PENDING_RECOVERY",
            "ESCALATED",
            "RECOVERY_LINK_CREATED"
        ]
    )


    # ------------------------------------------
    # PENDING RECOVERY
    # ------------------------------------------

    pending_recovery = sum(
        1
        for p in payments
        if p.status in [
            "PENDING_RECOVERY",
            "RECOVERY_LINK_CREATED"
        ]
    )


    # ------------------------------------------
    # ESCALATED
    # ------------------------------------------

    escalated = sum(
        1
        for p in payments
        if p.status == "ESCALATED"
    )


    # ------------------------------------------
    # TOTAL MONEY STILL AT RISK
    # ------------------------------------------

    total_at_risk = sum(
        float(p.amount or 0)
        for p in payments
        if p.status != "RECOVERED"
    )


    # ------------------------------------------
    # RECOVERY RATE
    #
    # Recovered / Total Payments
    # ------------------------------------------

    recovery_rate = (
        (recovered_payments / total_payments) * 100
        if total_payments > 0
        else 0
    )


    # ------------------------------------------
    # RESPONSE
    # ------------------------------------------

    return {

        "total_recovered":
            round(
                total_recovered,
                2
            ),

        "failed_payments":
            failed_payments,

        "recovered_payments":
            recovered_payments,

        "pending_recovery":
            pending_recovery,

        "escalated":
            escalated,

        "total_at_risk":
            round(
                total_at_risk,
                2
            ),

        "recovery_rate":
            round(
                recovery_rate,
                2
            )
    }

# ==========================================
# RECENT PAYMENTS
# ==========================================

@app.get("/dashboard/payments")
def dashboard_payments():

    db = SessionLocal()

    try:

        payments = (
            db.query(Payment)
            .order_by(
                Payment.created_at.desc()
            )
            .limit(20)
            .all()
        )

        return [
            {
                "payment_id": payment.payment_id,
                "amount": payment.amount,
                "payment_method": payment.payment_method,
                "failure_reason": payment.failure_reason,

                "recovery_probability":
                    round(
                        payment.recovery_probability * 100,
                        2
                    )
                    if payment.recovery_probability
                    else 0,

                "ai_action": payment.ai_action,

                "final_action": payment.final_action,

                "status": payment.status,

                "recovered_amount":
                    payment.recovered_amount,

                "created_at":
                    payment.created_at
            }

            for payment in payments
        ]

    finally:

        db.close()

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():

    dashboard_file = (
        Path(__file__).parent.parent
        / "templates"
        / "dashboard.html"
    )

    return dashboard_file.read_text(
        encoding="utf-8"
    )

@app.post("/recovery/{payment_id}")
def execute_recovery(
    payment_id: str,
    db=Depends(get_db)
):

    # Find payment
    payment = (
        db.query(Payment)
        .filter(Payment.payment_id == payment_id)
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    # Already recovered
    if payment.status == "RECOVERED":
        return {
            "status": "already_recovered",
            "payment_id": payment.payment_id,
            "message": "Payment is already recovered."
        }

    # Only policy-approved PAYMENT_LINK
    if payment.final_action != "PAYMENT_LINK":
        raise HTTPException(
            status_code=400,
            detail=(
                "Recovery not allowed. "
                f"Policy action is {payment.final_action}"
            )
        )

    if not payment.policy_allowed:
        raise HTTPException(
            status_code=400,
            detail="Policy engine did not allow recovery."
        )

    # Don't create duplicate link
    if payment.payment_link_id:
        return {
            "status": "link_already_exists",
            "payment_id": payment.payment_id,
            "payment_link_id": payment.payment_link_id,
            "payment_link": payment.payment_link
        }

    # Create Razorpay recovery link
    recovery_link = create_payment_link(
        payment.amount,
        payment.payment_id
    )

    # Save recovery link
    payment.payment_link_id = (
        recovery_link["payment_link_id"]
    )

    payment.payment_link = (
        recovery_link["payment_link"]
    )

    payment.status = "RECOVERY_LINK_CREATED"

    db.commit()
    db.refresh(payment)

    print("\n===================================")
    print("RECOVERY LINK CREATED")
    print("===================================")
    print("Payment ID:", payment.payment_id)
    print("Amount: ₹", payment.amount)
    print("Payment Link:", payment.payment_link)
    print("===================================\n")

    return {
        "status": "recovery_link_created",
        "payment_id": payment.payment_id,
        "amount": payment.amount,
        "payment_link_id": payment.payment_link_id,
        "payment_link": payment.payment_link
    }

@app.get("/test-payment", response_class=HTMLResponse)
def test_payment_page(
    request: Request,
    db: Session = Depends(get_db)
):

    payments = (
        db.query(Payment)
        .filter(
            Payment.status.in_([
                "FAILED",
                "PENDING_RECOVERY",
                "RECOVERY_LINK_CREATED"
            ])
        )
        .order_by(Payment.created_at.desc())
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="test_payment.html",
        context={
            "request": request,
            "payments": payments
        }
    )

@app.post("/test-payment/new")
def create_new_test_payment(
    amount: float = Form(...),
    payment_method: str = Form(...),
    db: Session = Depends(get_db)
):

    # Unique reference ID
    reference_id = f"TEST_{uuid.uuid4().hex[:10]}"

    # Create Razorpay Payment Link
    payment_data = create_payment_link(
        amount=amount,
        reference_id=reference_id
    )

    # Save new payment in database
    payment = Payment(
        payment_id=reference_id,

        amount=amount,

        payment_method=payment_method,

        # New payment is waiting for customer payment
        status="PENDING_RECOVERY",

        # Razorpay details
        payment_link_id=payment_data["payment_link_id"],
        payment_link=payment_data["payment_link"],

        # Initial values
        recovered_amount=0,

        # No failure/AI data for a fresh payment
        failure_reason=None,
        recovery_probability=None,
        prediction=None,
        ai_action=None,
        ai_confidence=None,
        ai_reason=None,
        final_action=None,
        policy_allowed=None,
        policy_reason=None,

        # Webhook will fill this after Razorpay sends event
        webhook_event_id=None
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    print("==========================================")
    print("🆕 NEW PAYMENT CREATED")
    print("==========================================")
    print("Payment ID:", payment.payment_id)
    print("Amount:", payment.amount)
    print("Payment Method:", payment.payment_method)
    print("Payment Link ID:", payment.payment_link_id)
    print("Payment Link:", payment.payment_link)
    print("Status:", payment.status)
    print("==========================================")

    return RedirectResponse(
        url=payment.payment_link,
        status_code=303
    )

@app.post("/test-payment/pay/{payment_id}")
def pay_failed_payment(
    payment_id: str,
    db: Session = Depends(get_db)
):

    # Payment database se find karo
    payment = (
        db.query(Payment)
        .filter(Payment.payment_id == payment_id)
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    # Already recovered hai to dobara payment link mat banao
    if payment.status == "RECOVERED":
        raise HTTPException(
            status_code=400,
            detail="Payment already recovered"
        )

    # Unique reference ID
    unique_reference_id = (
        f"RECOVERY_{payment.payment_id}_{uuid.uuid4().hex[:8]}"
    )

    # Razorpay payment link create karo
    razorpay_payment = create_payment_link(
        amount=payment.amount,
        reference_id=unique_reference_id
    )

    # Database me recovery link save karo
    payment.payment_link_id = razorpay_payment.get("payment_link_id")
    payment.payment_link = razorpay_payment.get("payment_link")
    payment.status = "RECOVERY_LINK_CREATED"

    db.commit()
    db.refresh(payment)

    print("\n==========================================")
    print("💰 RECOVERY LINK CREATED")
    print("==========================================")
    print("Payment ID:", payment.payment_id)
    print("Amount:", payment.amount)
    print("Payment Link:", payment.payment_link)
    print("==========================================")

    return RedirectResponse(
        url=payment.payment_link,
        status_code=303
    )