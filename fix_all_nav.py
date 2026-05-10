import re
import os

files = [
    'templates/about.html',
    'templates/Contact.html',
    'templates/Shop.html',
    'templates/Product.html',
    'templates/Index.html'
]

def fix_file(filepath):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    with open(filepath, 'r', encoding='utf-8') as f:
        c = f.read()

    before = c

    # Fix all .html href attributes (case-insensitive for HTML names)
    # Note: Flask routes are lowercase usually, so we map to lowercase routes
    c = c.replace('href="index.html"',   'href="/"')
    c = c.replace('href="Index.html"',   'href="/"')
    c = c.replace('href="shop.html"',    'href="/shop"')
    c = c.replace('href="Shop.html"',    'href="/shop"')
    c = c.replace('href="about.html"',   'href="/about"')
    c = c.replace('href="About.html"',   'href="/about"')
    c = c.replace('href="contact.html"', 'href="/contact"')
    c = c.replace('href="Contact.html"', 'href="/contact"')
    c = c.replace('href="product.html"', 'href="/product"')
    c = c.replace('href="Product.html"', 'href="/product"')

    # Fix variants with leading slash just in case
    c = c.replace('href="/index.html"',   'href="/"')
    c = c.replace('href="/Index.html"',   'href="/"')
    c = c.replace('href="/shop.html"',    'href="/shop"')
    c = c.replace('href="/Shop.html"',    'href="/shop"')
    c = c.replace('href="/about.html"',   'href="/about"')
    c = c.replace('href="/Contact.html"', 'href="/contact"')

    # Fix JS object style href:'shop.html'
    c = c.replace("href:'index.html'",   "href:'/'")
    c = c.replace("href:'Index.html'",   "href:'/'")
    c = c.replace("href:'shop.html'",    "href:'/shop'")
    c = c.replace("href:'Shop.html'",    "href:'/shop'")
    c = c.replace("href:'about.html'",   "href:'/about'")
    c = c.replace("href:'contact.html'", "href:'/contact'")
    c = c.replace("href:'product.html'", "href:'/product'")

    # Fix single-quote href attributes
    c = c.replace("href='index.html'",   "href='/'")
    c = c.replace("href='Index.html'",   "href='/'")
    c = c.replace("href='shop.html'",    "href='/shop'")
    c = c.replace("href='Shop.html'",    "href='/shop'")
    c = c.replace("href='about.html'",   "href='/about'")
    c = c.replace("href='contact.html'", "href='/contact'")
    c = c.replace("href='product.html'", "href='/product'")

    # Fix window.location and location.href
    c = c.replace("location.href='shop.html'",    "location.href='/shop'")
    c = c.replace("location.href='about.html'",   "location.href='/about'")
    c = c.replace("location.href='contact.html'", "location.href='/contact'")
    c = c.replace("location.href='product.html'", "location.href='/product'")
    c = c.replace("location.href='index.html'",   "location.href='/'")
    c = c.replace('location.href="shop.html"',    'location.href="/shop"')
    c = c.replace('location.href="about.html"',   'location.href="/about"')
    c = c.replace('location.href="contact.html"', 'location.href="/contact"')
    c = c.replace('location.href="product.html"', 'location.href="/product"')

    # Fix query string variants like shop.html?cat=
    c = re.sub(r'href="shop\.html\?', 'href="/shop?', c)
    c = re.sub(r"href='shop\.html\?", "href='/shop?", c)
    c = re.sub(r"href:'shop\.html\?", "href:'/shop?", c)
    c = re.sub(r'href="product\.html\?', 'href="/product?', c)
    c = re.sub(r"href='product\.html\?", "href='/product?", c)
    c = re.sub(r"href:'product\.html\?", "href:'/product?", c)

    # Fix location.href with query strings
    c = re.sub(r"location\.href\s*=\s*'shop\.html\?", "location.href='/shop?", c)
    c = re.sub(r'location\.href\s*=\s*"shop\.html\?', 'location.href="/shop?', c)
    c = re.sub(r"location\.href\s*=\s*'product\.html\?", "location.href='/product?", c)

    if c != before:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(c)
        print(f"Fixed navigation in {filepath}")
    else:
        print(f"No changes needed for {filepath}")

for f in files:
    fix_file(f)

print("Done with all files!")
