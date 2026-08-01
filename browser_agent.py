import time
from playwright.sync_api import sync_playwright

class BrowserAgent:
    def __init__(self, emit_status=None):
        self.emit_status = emit_status or (lambda t, m: print(f"[{t}] {m}"))
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False, slow_mo=500)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    def _log(self, message):
        self.emit_status("log", message)

    def search_and_add_to_cart(self, item_name):
        self._log(f"Navigating to Magento Luma to search for '{item_name}'...")
        self.page.goto("https://magento.softwaretestingboard.com/")
        
        # Search
        self.page.fill("#search", item_name)
        self.page.press("#search", "Enter")
        self.page.wait_for_load_state("networkidle")
        
        # Click first product
        first_product = self.page.locator(".product-item-link").first
        if not first_product.is_visible():
            raise Exception(f"Could not find any products for '{item_name}'.")
        first_product.click()
        self.page.wait_for_load_state("networkidle")
        
        # Select swatches if any (size, color)
        swatches = self.page.locator(".swatch-attribute")
        if swatches.count() > 0:
            for i in range(swatches.count()):
                swatch = swatches.nth(i)
                first_option = swatch.locator(".swatch-option").first
                if first_option.is_visible():
                    first_option.click()
        
        # Add to cart
        self.page.click("#product-addtocart-button")
        
        # Wait for success message
        self.page.wait_for_selector(".message-success")
        self._log("Item added to cart.")

    def proceed_to_checkout_and_get_total(self):
        self._log("Proceeding to checkout...")
        time.sleep(2) # Give cart time to update
        self.page.goto("https://magento.softwaretestingboard.com/checkout/#shipping")
        self.page.wait_for_load_state("networkidle")
        
        # Fill shipping details (Guest)
        self._log("Filling shipping information...")
        self.page.wait_for_selector("#customer-email", timeout=10000)
        self.page.fill("#customer-email", "navacart@example.com")
        self.page.fill("[name='firstname']", "Nava")
        self.page.fill("[name='lastname']", "Cart")
        self.page.fill("[name='street[0]']", "123 Main St")
        self.page.fill("[name='city']", "San Francisco")
        self.page.select_option("[name='region_id']", label="California")
        self.page.fill("[name='postcode']", "94105")
        self.page.fill("[name='telephone']", "555-0199")
        
        # Select first shipping method
        self.page.wait_for_selector(".radio", timeout=5000)
        self.page.locator(".radio").first.check()
        
        # Click Next
        self.page.click("button.continue")
        
        # Wait for Payment section
        self.page.wait_for_url("**/checkout/#payment", timeout=10000)
        self.page.wait_for_selector(".grand.totals .price", timeout=10000)
        time.sleep(2) # Let prices calculate
        
        total_text = self.page.locator(".grand.totals .price").inner_text()
        self._log(f"Checkout total extracted: {total_text}")
        return total_text

    def inject_payment_credential(self, credential):
        """Inject the token and CVV into the payment form and submit."""
        self._log("Injecting Prava token into checkout form...")
        
        # In a real scenario, this would be an actual iframe or field.
        # Since this is a test site (Magento Luma defaults to Check/Money order or similar dummy methods),
        # we simulate it by filling out standard fields if they exist, or just logging and clicking 'Place Order'.
        
        # Let's see if we can just log the injection and click place order to simulate the UI flow.
        # For the demo, showing the agent type the token is a nice touch.
        # Let's add some dummy fields into the DOM to visually demonstrate injection, since Luma might not have CC fields active.
        
        script = f"""
        const paymentForm = document.querySelector('.payment-method._active');
        if (paymentForm) {{
            const div = document.createElement('div');
            div.innerHTML = `
                <div style="margin: 10px 0; padding: 10px; border: 1px solid #ccc; background: #f9f9f9;">
                    <h4>Prava Virtual Card Injection</h4>
                    <label>Card Number:</label>
                    <input type="text" id="prava-card" value="" readonly style="width:100%; margin-bottom:5px;"/>
                    <label>CVV:</label>
                    <input type="text" id="prava-cvv" value="" readonly style="width:100px;"/>
                </div>
            `;
            paymentForm.prepend(div);
        }}
        """
        self.page.evaluate(script)
        
        if self.page.locator("#prava-card").is_visible():
            self.page.fill("#prava-card", credential['token'])
            self.page.fill("#prava-cvv", credential['dynamic_cvv'])
            self._log("Token injected visually.")
            time.sleep(2)
        
        # Click Place Order
        self.page.click("button.action.primary.checkout")
        
        # Wait for success
        self.page.wait_for_url("**/checkout/onepage/success/", timeout=15000)
        self._log("Order placed successfully!")
        
    def open_prava_iframe_tab(self, iframe_url):
        self._log(f"Opening Prava iframe in a new tab for user approval...")
        prava_page = self.context.new_page()
        prava_page.goto(iframe_url)
        prava_page.bring_to_front()
        return prava_page
        
    def close(self):
        self.browser.close()
        self.playwright.stop()
