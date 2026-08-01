import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("NEXT_PUBLIC_BACKEND_URL", "https://sandbox.api.prava.space")
SECRET_KEY = os.getenv("MERCHANT_SECRET_KEY")

def create_session(total_amount, merchant_name, merchant_url, item_desc):
    if not SECRET_KEY:
        raise ValueError("MERCHANT_SECRET_KEY is missing from environment variables.")

    url = f"{BACKEND_URL}/v1/sessions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {SECRET_KEY}"
    }
    
    import re
    # Clean up amount (e.g. '$45.00' or ' 45.00 ' -> '45.00')
    clean_amount = re.sub(r'[^\d.]', '', str(total_amount))

    payload = {
        "user_id": "navacart_user_1",
        "user_email": "navacart@example.com",
        "total_amount": clean_amount,
        "currency": "USD",
        "description": "AI-assisted purchase",
        "purchase_context": [{
            "merchant_details": {
                "name": merchant_name,
                "url": merchant_url,
                "country_code_iso2": "US"
            },
            "product_details": [{
                "description": item_desc,
                "unit_price": clean_amount,
                "quantity": 1
            }]
        }]
    }

    print(f"Creating Prava session for ${clean_amount} at {merchant_name}...")
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()
    return data

def poll_payment_result(session_id, max_attempts=60, interval=3):
    """Polls Prava for the payment result. Returns the credential if successful."""
    url = f"{BACKEND_URL}/v1/sessions/{session_id}/payment-result"
    headers = {
        "Authorization": f"Bearer {SECRET_KEY}"
    }
    
    print(f"Polling for payment result (session {session_id})... Waiting for user approval.")
    for _ in range(max_attempts):
        res = requests.get(url, headers=headers)
        res.raise_for_status()
        data = res.json()
        
        status = data.get("status")
        if status == "completed":
            txn = data["transactions"][0]["line_items"][0]
            print("Payment completed! Credential retrieved.")
            return {
                "token": txn["token"],
                "dynamic_cvv": txn["dynamic_cvv"],
                "expiry_month": txn["expiry_month"],
                "expiry_year": txn["expiry_year"],
                "txn_ref_id": txn["txn_ref_id"]
            }
        elif status == "failed":
            error_msg = "Payment failed"
            if "transactions" in data and len(data["transactions"]) > 0:
                if "error" in data["transactions"][0]:
                    error_msg = data["transactions"][0]["error"].get("message", error_msg)
            raise RuntimeError(f"Prava Payment Failed: {error_msg}")
        
        time.sleep(interval)
        
    raise TimeoutError("Polling timed out waiting for user passkey approval.")

def report_status(session_id, txn_ref_id, status_outcome="APPROVED"):
    """Reports the final outcome back to Prava."""
    url = f"{BACKEND_URL}/v1/sessions/{session_id}/report-status"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {SECRET_KEY}"
    }
    payload = {
        "txn_ref_id": txn_ref_id,
        "txn_status": status_outcome
    }
    print(f"Reporting status {status_outcome} to Prava...")
    res = requests.post(url, json=payload, headers=headers)
    res.raise_for_status()
    print("Status reported successfully.")
