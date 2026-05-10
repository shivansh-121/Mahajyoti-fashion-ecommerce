import re

with open('templates/Index.html', encoding='utf-8') as f:
    c = f.read()

before = c

# Fix all .html href attributes
c = c.replace('href="index.html"',   'href="/"')
c = c.replace('href="Index.html"',   'href="/"')
c = c.replace('href="shop.html"',    'href="/shop"')
c = c.replace('href="Shop.html"',    'href="/shop"')
c = c.replace('href="about.html"',   'href="/about"')
c = c.replace('href="about.html"',   'href="/about"')
c = c.replace('href="contact.html"', 'href="/contact"')
c = c.replace('href="Contact.html"', 'href="/contact"')
c = c.replace('href="product.html"', 'href="/product"')
c = c.replace('href="Product.html"', 'href="/product"')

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
c = c.replace("href='shop.html'",    "href='/shop'")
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

with open('templates/Index.html', 'w', encoding='utf-8') as f:
    f.write(c)

# Count changes
changes = sum(1 for a, b in zip(before, c) if a != b)
print("Done! File saved.")

# Verify - find any remaining .html refs
remaining = re.findall(r'(?:href|location)[^"\']*["\'][^"\']*\.html[^"\']*["\']', c)
remaining = [r for r in remaining if 'http' not in r]
if remaining:
    print(f"WARNING - {len(remaining)} links still have .html:")
    for r in remaining[:10]:
        print(f"  {r}")
else:
    print("All navigation links are fixed!")