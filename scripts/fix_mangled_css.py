import os
import re

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

def fix_file_index(content):
    # For Index.html (multiline)
    pattern = r"`px;\s*align-items:\s*center;\s*\}"
    replacement = """.desk-nav {
      display: flex;
      gap: 40px;
      align-items: center;
    }"""
    return re.sub(pattern, replacement, content)

def fix_file_others(content):
    # For others (single line)
    pattern = r"`px;\s*align-items:\s*center;\s*\}"
    replacement = """.desk-nav { display: flex; gap: 40px; align-items: center; }"""
    return re.sub(pattern, replacement, content)

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        if f == "Index.html":
             new_content = fix_file_index(content)
        else:
             new_content = fix_file_others(content)
             
        if content != new_content:
             with open(path, 'w', encoding='utf-8') as file:
                 file.write(new_content)
             print(f"Fixed CSS in {f}")
        else:
             print(f"No match for regex in {f}")
    else:
        print(f"Missing file {f}")
        
print("Execution Complete")
