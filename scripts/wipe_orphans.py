import os
import re
import base64

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html", "account.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

svg_content = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 60'><defs><linearGradient id='goldGrad' x1='0%' y1='0%' x2='100%' y2='100%'><stop offset='0%' stop-color='#F3D57F'/><stop offset='25%' stop-color='#C69320'/><stop offset='50%' stop-color='#FFF7DB'/><stop offset='75%' stop-color='#A47B16'/><stop offset='100%' stop-color='#6F4E02'/></linearGradient><linearGradient id='goldText' x1='0%' y1='100%' x2='100%' y2='0%'><stop offset='0%' stop-color='#C69320'/><stop offset='50%' stop-color='#FFF7DB'/><stop offset='100%' stop-color='#A47B16'/></linearGradient></defs><circle cx='30' cy='30' r='28' fill='none' stroke='url(#goldGrad)' stroke-width='1.8'/><circle cx='30' cy='30' r='23' fill='none' stroke='url(#goldGrad)' stroke-width='0.7' stroke-dasharray='2,2'/><polygon points='30,1 32,4 30,7 28,4' fill='url(#goldGrad)'/><polygon points='30,59 32,56 30,53 28,56' fill='url(#goldGrad)'/><polygon points='1,30 4,28 7,30 4,32' fill='url(#goldGrad)'/><polygon points='59,30 56,28 53,30 56,32' fill='url(#goldGrad)'/><rect x='12' y='12' width='36' height='36' rx='2' fill='none' stroke='url(#goldGrad)' stroke-width='0.6' transform='rotate(45 30 30)' opacity='0.6'/><text x='30' y='30' text-anchor='middle' dominant-baseline='central' font-family='Cinzel, serif' font-size='21' font-weight='600' fill='url(#goldText)' style='letter-spacing: 0.05em;'>MF</text></svg>"""

b64_svg = base64.b64encode(svg_content.encode('utf-8')).decode('utf-8')
link_tag = f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{b64_svg}">'

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Match from <head> to <meta charset="UTF-8" />
    pattern = r'(<head>)(.*?)(<meta charset="UTF-8"\s*/?>)'
    
    if re.search(pattern, content, re.DOTALL | re.IGNORECASE):
        def replace_head(match):
            return f"{match.group(1)}\n  {link_tag}\n  {match.group(3)}"
        content = re.sub(pattern, replace_head, content, flags=re.DOTALL | re.IGNORECASE)
        print(f"Purged Orphans and Reset Head on {filepath}")
    else:
        print(f"Could not match head-to-meta pattern in {filepath}")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        fix_file(path)
    else:
         print(f"File missing: {path}")
