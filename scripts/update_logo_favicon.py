import os
import re

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html", "account.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

new_svg = """<svg class="logo-svg" width="34" height="34" viewBox="0 0 54 54" xmlns="http://www.w3.org/2000/svg">
  <circle cx="27" cy="27" r="25" fill="none" stroke="#B8935A" stroke-width="1.2" />
  <circle cx="27" cy="27" r="21" fill="none" stroke="#B8935A" stroke-width="0.5" stroke-dasharray="3,3" />
  <text x="27.5" y="27.5" text-anchor="middle" dominant-baseline="central" font-family="Cinzel, serif" font-size="18" font-weight="500" fill="#B8935A">MF</text>
</svg>"""

favicon_tag = """<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 54 54'><circle cx='27' cy='27' r='25' fill='none' stroke='%23B8935A' stroke-width='1.2'/><circle cx='27' cy='27' r='21' fill='none' stroke='%23B8935A' stroke-width='0.5' stroke-dasharray='3,3'/><text x='27.5' y='27.5' text-anchor='middle' dominant-baseline='central' font-family='Cinzel, serif' font-size='18' font-weight='500' fill='%23B8935A'>MF</text></svg>">"""

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Replace Logo SVG inside <a href="/" class="logo-wrap">
    pattern_svg = r'(<a href="/" class="logo-wrap">\s*)<svg[^>]*>.*?</svg>'
    if re.search(pattern_svg, content, re.DOTALL):
        content = re.sub(pattern_svg, r'\1' + new_svg, content, flags=re.DOTALL)
        print(f"Updated Logo in {filepath}")
    else:
        print(f"Logo container not found in {filepath}")

    # 2. Add Favicon right after <head>
    if '<head>' in content:
        content = content.replace('<head>', f'<head>\n  {favicon_tag}')
        print(f"Added Favicon to {filepath}")
    else:
        print(f"Head tag not found in {filepath}")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        fix_file(path)
    else:
        print(f"File missing: {path}")
