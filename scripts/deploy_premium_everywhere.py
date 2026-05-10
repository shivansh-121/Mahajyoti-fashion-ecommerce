import os
import re

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html", "account.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

new_svg_template = """<svg class="logo-svg" width="{width}" height="{height}" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F3D57F" />
      <stop offset="25%" stop-color="#C69320" />
      <stop offset="50%" stop-color="#FFF7DB" />
      <stop offset="75%" stop-color="#A47B16" />
      <stop offset="100%" stop-color="#6F4E02" />
    </linearGradient>
    <linearGradient id="goldText" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#C69320" />
      <stop offset="50%" stop-color="#FFF7DB" />
      <stop offset="100%" stop-color="#A47B16" />
    </linearGradient>
  </defs>
  <circle cx="30" cy="30" r="28" fill="none" stroke="url(#goldGrad)" stroke-width="1.8" />
  <circle cx="30" cy="30" r="23" fill="none" stroke="url(#goldGrad)" stroke-width="0.7" stroke-dasharray="2,2" opacity="0.8" />
  <polygon points="30,1 32,4 30,7 28,4" fill="url(#goldGrad)" />
  <polygon points="30,59 32,56 30,53 28,56" fill="url(#goldGrad)" />
  <polygon points="1,30 4,28 7,30 4,32" fill="url(#goldGrad)" />
  <polygon points="59,30 56,28 53,30 56,32" fill="url(#goldGrad)" />
  <rect x="12" y="12" width="36" height="36" rx="2" fill="none" stroke="url(#goldGrad)" stroke-width="0.6" transform="rotate(45 30 30)" opacity="0.6"/>
  <text x="30" y="30" text-anchor="middle" dominant-baseline="central" font-family="Cinzel, serif" font-size="21" font-weight="600" fill="url(#goldText)" style="letter-spacing: 0.05em;">MF</text>
</svg>"""

favicon_tag = """<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 60'><defs><linearGradient id='goldGrad' x1='0%25' y1='0%25' x2='100%25' y2='100%25'><stop offset='0%25' stop-color='%23F3D57F'/><stop offset='25%25' stop-color='%23C69320'/><stop offset='50%25' stop-color='%23FFF7DB'/><stop offset='75%25' stop-color='%23A47B16'/><stop offset='100%25' stop-color='%236F4E02'/></linearGradient><linearGradient id='goldText' x1='0%25' y1='100%25' x2='100%25' y2='0%25'><stop offset='0%25' stop-color='%23C69320'/><stop offset='50%25' stop-color='%23FFF7DB'/><stop offset='100%25' stop-color='%23A47B16'/></linearGradient></defs><circle cx='30' cy='30' r='28' fill='none' stroke='url(%23goldGrad)' stroke-width='1.8'/><circle cx='30' cy='30' r='23' fill='none' stroke='url(%23goldGrad)' stroke-width='0.7' stroke-dasharray='2,2'/><polygon points='30,1 32,4 30,7 28,4' fill='url(%23goldGrad)'/><polygon points='30,59 32,56 30,53 28,56' fill='url(%23goldGrad)'/><polygon points='1,30 4,28 7,30 4,32' fill='url(%23goldGrad)'/><polygon points='59,30 56,28 53,30 56,32' fill='url(%23goldGrad)'/><rect x='12' y='12' width='36' height='36' rx='2' fill='none' stroke='url(%23goldGrad)' stroke-width='0.6' transform='rotate(45 30 30)' opacity='0.6'/><text x='30' y='30' text-anchor='middle' dominant-baseline='central' font-family='Cinzel, serif' font-size='21' font-weight='600' fill='url(%23goldText)' style='letter-spacing: 0.05em;'>MF</text></svg>">"""

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update/Add Favicon right after <head>
    # Clear old favicons if placed earlier
    content = re.sub(r'<link rel="icon"[^>]*>', '', content)
    if '<head>' in content:
        content = content.replace('<head>', f'<head>\n  {favicon_tag}')
        print(f"Set Favicon in {filepath}")

    # 2. Match all SVGs referencing viewBox="0 0 54 54"
    pattern = r'<svg[^>]*viewBox=["\']0 0 54 54["\'][^>]*>.*?</svg>'
    
    def replace_svg(match):
        full_tag = match.group(0)
        width_match = re.search(r'width=["\'](\d+)["\']', full_tag)
        height_match = re.search(r'height=["\'](\d+)["\']', full_tag)
        width = width_match.group(1) if width_match else "34"
        height = height_match.group(1) if height_match else "34"
        return new_svg_template.format(width=width, height=height)

    match_count = len(re.findall(pattern, content, flags=re.DOTALL))
    if match_count > 0:
        content = re.sub(pattern, replace_svg, content, flags=re.DOTALL)
        print(f"Updated {match_count} logo(s) in {filepath}")
    else:
        print(f"No logos matched with 0 0 54 54 in {filepath}")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        fix_file(path)
    else:
        print(f"File missing: {path}")
