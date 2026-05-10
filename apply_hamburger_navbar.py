import os
import re

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

def apply_layout_changes(content, filename):
    # 1. CSS Modifications
    # Hide .desk-nav completely on all screens
    if '.desk-nav {' in content:
         content = re.sub(r'(\.desk-nav\s*\{[^}]*\})', r'.desk-nav { display: none !important; }', content)
    
    # Enable .ham-btn globally
    content = re.sub(
         r'(\.ham-btn\s*\{\s*display:\s*)none\b', 
         r'\1flex !important', 
         content
    )

    # 2. HTML Modifications
    # Check if `.ham-btn` is already at the start inside `.header-inner`
    if '<div class="header-inner">\n      <button class="ham-btn"' in content:
         print(f"HTML already optimized for {filename}")
         return content

    # Find the hamburger button
    ham_match = re.search(r'(<button class="ham-btn".*?</button>)', content, re.DOTALL)
    if ham_match:
         ham_btn = ham_match.group(1)
         # Remove from current location
         content = content.replace(ham_btn, "")
         # Insert as FIRST child of `.header-inner`
         content = re.sub(r'(<div class="header-inner">)', r'\1\n      ' + ham_btn, content)
         print(f"Moved .ham-btn in {filename}")
    else:
         print(f"Could not find .ham-btn in {filename}")

    return content

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = apply_layout_changes(content, f)
        
        if content != new_content:
             with open(path, 'w', encoding='utf-8') as file:
                 file.write(new_content)
             print(f"Updated layout in {f}")
        else:
             print(f"No changes made to {f}")
    else:
        print(f"Missing file {f}")

print("Execution Complete")
