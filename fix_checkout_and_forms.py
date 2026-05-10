import os
import glob
import re

TEMPLATES_DIR = r"C:\Users\hp\Downloads\Mahajyotifashion\templates"

def replace_checkout():
    for filepath in glob.glob(os.path.join(TEMPLATES_DIR, "*.html")):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        new_content = content.replace(
            '''<button class="cart-checkout-btn" onclick="showToast('Checkout coming soon!')">Proceed to Checkout</button>''',
            '''<button class="cart-checkout-btn" onclick="window.location.href='/?checkout=true'">Proceed to Checkout</button>'''
        )
        # Handle some cases where quotes might be different
        new_content = new_content.replace(
            '''<button class="cart-checkout-btn" onclick='showToast("Checkout coming soon!")'>Proceed to Checkout</button>''',
            '''<button class="cart-checkout-btn" onclick="window.location.href='/?checkout=true'">Proceed to Checkout</button>'''
        )
        
        # In Index.html add auto open checkout logic if not present
        if "Index.html" in filepath:
            if "const urlParams = new URLSearchParams(window.location.search);" not in new_content:
                js_logic = """
    // Auto open checkout if URL param exists
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('checkout') === 'true') {
      setTimeout(() => { openCheckout(); }, 500);
    }
"""
                # find end of script or specific location
                if "document.addEventListener('DOMContentLoaded'" in new_content:
                    new_content = new_content.replace(
                        "document.addEventListener('DOMContentLoaded', () => {",
                        f"document.addEventListener('DOMContentLoaded', () => {{{js_logic}"
                    )

        if content != new_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            print(f"Updated checkout in {os.path.basename(filepath)}")

def fix_forms():
    # Fix user_login.html
    login_path = os.path.join(TEMPLATES_DIR, "user_login.html")
    if os.path.exists(login_path):
        with open(login_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        if '<form id="loginForm"' not in content:
            content = content.replace('<div class="login-box">', '<form id="loginForm" class="login-box" onsubmit="event.preventDefault(); window.doLogin();">')
            content = content.replace('<button class="auth-btn" onclick="doLogin()">Log In</button>', '<button type="submit" class="auth-btn">Log In</button>')
            content = content.replace('</div>\n    <div class="auth-footer">', '</form>\n    <div class="auth-footer">')
            
            with open(login_path, "w", encoding="utf-8") as f:
                f.write(content)
            print("Fixed forms in user_login.html")

    # Fix register.html
    register_path = os.path.join(TEMPLATES_DIR, "register.html")
    if os.path.exists(register_path):
        with open(register_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        if '<form id="registerForm"' not in content:
            content = content.replace('<div class="login-box">', '<form id="registerForm" class="login-box" onsubmit="event.preventDefault(); window.doRegister();">')
            content = content.replace('<button class="auth-btn" onclick="doRegister()">Create Account</button>', '<button type="submit" class="auth-btn">Create Account</button>')
            content = content.replace('</div>\n    <div class="auth-footer">', '</form>\n    <div class="auth-footer">')
            
            with open(register_path, "w", encoding="utf-8") as f:
                f.write(content)
            print("Fixed forms in register.html")

def fix_shop_race_condition():
    shop_path = os.path.join(TEMPLATES_DIR, "Shop.html")
    if os.path.exists(shop_path):
        with open(shop_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        content = content.replace('<h2 id="catTitle">All Sarees <span id="prodCount" style="font-size:16px; font-weight:normal; color:#666">(Showing 0 sarees)</span></h2>', 
                                  '<h2 id="catTitle">All Sarees <span id="prodCount" style="font-size:16px; font-weight:normal; color:#666">(Loading sarees...)</span></h2>')
        
        with open(shop_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("Fixed Shop race condition message")

if __name__ == "__main__":
    replace_checkout()
    fix_forms()
    fix_shop_race_condition()
