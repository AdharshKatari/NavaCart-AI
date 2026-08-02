<<<<<<< HEAD
# NavaCart AI

NavaCart AI is a voice-first, hands-free shopping agent that allows you to speak a shopping request and have it carried through to a real purchase—protected by Prava's tokenized, passkey-verified credential flow. 

Built for the **Agentic Commerce Hackathon (Devfolio × Prava) — Aug 1–2, 2026**.

## Features
- **Voice-First Command Center**: Premium web dashboard leveraging Web Speech API.
- **Autonomous Playwright Agent**: Automatically navigates, adds items to the cart, and extracts checkout totals from the merchant.
- **Guardrail Safety Intercept (GSI)**: A mandatory human-confirmation step using Prava's passkey authentication before any money moves.

## Setup & Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Configure API Keys**
   Create a `.env` file in the root directory (never commit this to version control!) and populate your Prava Sandbox and Gemini keys:
   ```env
   NEXT_PUBLIC_BACKEND_URL=https://sandbox.api.prava.space
   MERCHANT_SECRET_KEY=sk_test_your_prava_secret_key
   NEXT_PUBLIC_PUBLISHABLE_KEY=pk_test_your_prava_pub_key
   GEMINI_API_KEY=AIzaSy_your_gemini_key
   ```

3. **Run the Dashboard**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your web browser.

## Disclosures for Hackathon Judging

> **Payment Injection Workaround on Magento Luma QA Site**
> The target merchant for this demo is the Magento Luma QA site (`https://magento.softwaretestingboard.com/`). This site is an open QA environment and does not have a live card processor gateway to consume our token. 
> 
> Therefore, we demonstrate the **real** Prava session creation, the **real** passkey approval, and the **real** network token retrieval perfectly via the Prava Sandbox SDK. Since the merchant has no card fields, our agent constructs a dummy card-entry UI injection to visually simulate entering the real Prava token and dynamic CVV before submitting the order. The purchase loop works entirely as it would in production on a supported gateway.
=======
# NavaCart-AI
Voice-first shopping agent with real-time browser automation and Prava-powered, human-confirmed one-time payment tokens.
>>>>>>> 323fb7d58515ec84c6840d4eb0b76085ee428f7a
