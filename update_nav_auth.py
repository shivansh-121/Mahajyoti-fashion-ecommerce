import os
import re

files = ["Index.html", "Shop.html", "about.html", "Contact.html", "Product.html", "account.html"]
base = r"c:\Users\hp\Downloads\Mahajyotifashion\templates"

# This replaces the static navLinks and rendering with a dynamic fetch('/api/auth/me') implementation.
dynamic_nav_code = """async function renderNav() {
    let user = null;
    try {
      const res = await fetch('/api/auth/me', { credentials: 'include' });
      const data = await res.json();
      if (data.success) user = data.user;
    } catch(e) {}

    const navLinks = [
      {
        label: 'Shop', href: '/shop', key: 'shop', sub: [
          { label: 'All Sarees', href: '/shop' },
          { label: 'Festive Collection', href: '/shop?cat=Festive' },
          { label: 'Daily Wear', href: '/shop?cat=Daily+Wear' },
          { label: 'New Arrivals', href: '/shop?badge=New+Arrival' },
          { label: 'On Sale', href: '/shop?badge=Sale' },
        ]
      },
      { label: 'About', href: '/about', key: 'about' },
      { label: 'Contact', href: '/contact', key: 'contact' },
    ];

    if (user) {
      navLinks.push({ label: 'Account', href: '#', key: 'account', sub: [
        { label: 'Dashboard', href: '/account' },
        { label: 'Logout', href: '#', onclick: 'doLogout(); return false;' }
      ]});
    } else {
      navLinks.push({ label: 'Login', href: '/login', key: 'login' });
    }

    const deskNav = document.getElementById('deskNavEl');
    if (deskNav) {
      deskNav.innerHTML = navLinks.map(n => {
        if (n.sub) return `<div class="nav-dropdown">
          <a href="${n.href}" class="${typeof activePage !== 'undefined' && activePage === n.key ? 'active' : ''}"> ${n.label} <span class="arr">▾</span></a>
          <div class="dropdown-menu">${n.sub.map(s => `<a href="${s.href}" ${s.onclick ? `onclick="${s.onclick}"` : ''}>${s.label}</a>`).join('')}</div>
        </div>`;
        return `<a href="${n.href}" class="${typeof activePage !== 'undefined' && activePage === n.key ? 'active' : ''}" ${n.onclick ? `onclick="${n.onclick}"` : ''}>${n.label}</a>`;
      }).join('');
    }

    const drawer = document.getElementById('mobileDrawer');
    if (drawer) {
      drawer.innerHTML = `
        <div class="drawer-top">
          <span class="drawer-logo">MAHAJYOTI</span>
          <button class="drawer-close" onclick="closeMobileNav()">✕</button>
        </div>
        <nav class="drawer-nav">
          <a href="/" class="${typeof activePage !== 'undefined' && activePage==='home'?'active':''}">Home <span class="arr">→</span></a>
          <a href="/shop" class="${typeof activePage !== 'undefined' && activePage==='shop'?'active':''}">Shop All Sarees <span class="arr">→</span></a>
          <a href="/shop?cat=Festive" class="">Festive Collection <span class="arr">→</span></a>
          <a href="/shop?cat=Daily+Wear" class="">Daily Wear <span class="arr">→</span></a>
          <a href="/about" class="${typeof activePage !== 'undefined' && activePage==='about'?'active':''}">About Us <span class="arr">→</span></a>
          <a href="/contact" class="${typeof activePage !== 'undefined' && activePage==='contact'?'active':''}">Contact <span class="arr">→</span></a>
          ${user ? `<a href="/account">My Account <span class="arr">→</span></a><a href="#" onclick="doLogout(); return false;">Logout (${user.name}) <span class="arr">→</span></a>` : `<a href="/login" class="">Login <span class="arr">→</span></a>`}
        </nav>
        <div class="drawer-contact">
          <p>📍 Shreeji Textile Market, Ring Road, Surat</p>
          <a href="tel:9377700045">📞 93777 00045</a>
          <a href="tel:9313173355">📞 93131 73355</a>
          <a href="mailto:mahajyoti17@gmail.com">✉ mahajyoti17@gmail.com</a>
        </div>`;
    }
  }
  renderNav();

  async function doLogout() {
    try {
      await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' });
      localStorage.removeItem('mj_cart');
      window.location.href = '/';
    } catch (e) {
      console.error('Logout failed:', e);
      alert('Logout Error: ' + e.message);
    }
  }
  window.doLogout = doLogout;
"""



def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update dynamic Nav logic (Overwriting previous run if it exists)
    start_idx = content.find("async function renderNav()")
    if start_idx == -1:
        start_idx = content.find("const navLinks = [")
        if start_idx == -1:
            start_idx = content.find("const navLinks=[")
    
    if start_idx == -1:
         print(f"Skipping {filepath} - nav index not found")
         return

    end_idx = content.find("// Cart HTML", start_idx)
    if end_idx == -1:
         print(f"Skipping {filepath} - Cart HTML comment not found")
         return

    # Replace block
    content = content[:start_idx] + dynamic_nav_code + "\n\n  " + content[end_idx:]
    
    # 2. Fix CSS Gap in .desk-nav
    content = re.sub(r'(\.desk-nav\s*\{[^}]*gap:\s*)28px', r'\140px', content)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Updated {filepath}")

for f in files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        fix_file(path)
    else:
        print(f"File missing: {path}")
