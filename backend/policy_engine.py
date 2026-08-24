def validate_action(payment, ai_result, recovery_probability):

    failure_reason = payment["failure_reason"]
    retry_count = payment["retry_count"]
    days_overdue = payment["days_overdue"]

    ai_action = ai_result["recommended_action"]

    # --------------------------------
    # RULE 1: RETRY LIMIT
    # --------------------------------

    if retry_count >= 2:

        return {
            "final_action": "ESCALATE",
            "allowed": False,
            "reason": "Maximum retry limit reached."
        }


    # --------------------------------
    # RULE 2: HIGHLY OVERDUE
    # --------------------------------

    if days_overdue >= 15:

        return {
            "final_action": "ESCALATE",
            "allowed": False,
            "reason": "Payment is significantly overdue."
        }


    # --------------------------------
    # RULE 3: EXPIRED CARD
    # --------------------------------

    if failure_reason == "card_expired":

        return {
            "final_action": "UPDATE_PAYMENT_METHOD",
            "allowed": True,
            "reason": "Expired card should not be retried."
        }


    # --------------------------------
    # RULE 4: LIMIT EXCEEDED
    # --------------------------------

    if failure_reason == "limit_exceeded":

        return {
            "final_action": "UPDATE_PAYMENT_METHOD",
            "allowed": True,
            "reason": "Use another payment method."
        }


    # --------------------------------
    # RULE 5: NETWORK / UPI FAILURE
    # --------------------------------

    if failure_reason in ["network_error", "upi_failure"]:

        if retry_count < 2:

            return {
                "final_action": "RETRY_LATER",
                "allowed": True,
                "reason": "Transient failure can be safely retried."
            }


    # --------------------------------
    # RULE 6: INSUFFICIENT FUNDS
    # --------------------------------

    if failure_reason == "insufficient_funds":

        if recovery_probability >= 0.65:

            if ai_action in [
                "PAYMENT_LINK",
                "SEND_REMINDER"
            ]:

                return {
                    "final_action": ai_action,
                    "allowed": True,
                    "reason": "High recovery probability and safe recovery action."
                }

            return {
                "final_action": "SEND_REMINDER",
                "allowed": True,
                "reason": "AI action was outside the allowed recovery actions."
            }

        return {
            "final_action": "SEND_REMINDER",
            "allowed": True,
            "reason": "Recovery probability is below the payment-link threshold."
        }


    # --------------------------------
    # RULE 7: BANK DECLINED
    # --------------------------------

    if failure_reason == "bank_declined":

        if ai_action == "PAYMENT_LINK":

            return {
                "final_action": "PAYMENT_LINK",
                "allowed": True,
                "reason": "Alternative payment path is allowed."
            }

        return {
            "final_action": "PAYMENT_LINK",
            "allowed": True,
            "reason": "Bank decline requires an alternative payment path."
        }


    # --------------------------------
    # DEFAULT
    # --------------------------------

    return {
        "final_action": "ESCALATE",
        "allowed": False,
        "reason": "No safe automated recovery policy matched."
    }