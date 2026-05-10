import os
import re

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Match .header-inner of mobile grid
    pattern = r'(\.header-inner\s*\{[^}]*auto\s*1fr\s*auto[^}]*\})'
    
    if re.search(pattern, content):
        new_style = "\n  .logo-text { font-size: 1.15rem; white-space: nowrap; }"
        # Replace the matched element with itself + our new rule
        content = re.sub(pattern, r'\1' + new_style, content)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated {filepath}")
    else:
        print(f"No mobile header-inner found in {filepath}")

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        fix_file(path)
    else:
        print(f"File missing: {path}")
