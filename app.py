from flask import Flask, request, jsonify, render_template, Response
import os
import json
import threading
import queue
import time
from google import genai
from browser_agent import BrowserAgent
from payment_gateway import create_session, poll_payment_result, report_status
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

status_queue = queue.Queue()

def emit_status(msg_type, message):
    status_queue.put({"type": msg_type, "data": message})
    print(f"[{msg_type.upper()}] {message}")

def parse_intent(text):
    prompt = f"""
    You are an AI intent parser for a shopping assistant.
    The user said: "{text}"
    Extract the main single item the user wants to buy. 
    If it's ambiguous, set status to "clarification_required" and provide a message asking to clarify.
    If it's clear, set status to "ready".
    Return ONLY a JSON object: {{"item": "...", "status": "ready" | "clarification_required", "message": "..."}}
    """
    try:
        response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
        result = response.text.strip()
        if result.startswith("```json"):
            result = result.replace("```json", "").replace("```", "").strip()
        return json.loads(result)
    except Exception as e:
        print(f"Error parsing intent: {e}")
        return None

def execute_shopping_flow(command):
    try:
        emit_status("log", f"Parsing intent for: '{command}'")
        intent = parse_intent(command)
        
        if not intent:
            emit_status("error", "Error understanding the command.")
            return

        if intent.get("status") == "clarification_required":
            emit_status("error", intent.get("message", "Could you please clarify?"))
            return

        item = intent.get("item")
        emit_status("log", f"Intent parsed: User wants to buy '{item}'")
        emit_status("log", "Launching autonomous browser...")
        
        agent = BrowserAgent(emit_status)
        try:
            agent.search_and_add_to_cart(item)
            total = agent.proceed_to_checkout_and_get_total()
            emit_status("log", f"Cart total extracted: {total}")
            emit_status("log", "Generating secure payment session...")
            
            session_data = create_session(total, "Magento Luma", "https://magento.softwaretestingboard.com", item)
            
            emit_status("log", "Awaiting biometric approval via Prava Passkey...")
            agent.open_prava_iframe_tab(session_data['iframe_url'])
            
            credential = poll_payment_result(session_data['session_id'])
            emit_status("log", "Passkey approved! Generating one-time credential...")
            
            agent.page.bring_to_front()
            agent.inject_payment_credential(credential)
            report_status(session_data['session_id'], credential['txn_ref_id'], "APPROVED")
            
            emit_status("success", "Order successfully placed!")
            time.sleep(15)
        finally:
            agent.close()
    except Exception as e:
        emit_status("error", f"Operation failed: {str(e)}")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/shop", methods=["POST"])
def shop():
    data = request.json
    command = data.get("command")
    if not command:
        return jsonify({"error": "No command provided"}), 400
    
    threading.Thread(target=execute_shopping_flow, args=(command,)).start()
    return jsonify({"status": "started"})

@app.route("/api/stream")
def stream():
    def event_stream():
        while True:
            msg = status_queue.get()
            yield f"data: {json.dumps(msg)}\n\n"
    return Response(event_stream(), mimetype="text/event-stream")

if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True, use_reloader=False)
