<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=200&section=header&text=Mahajyoti%20Fashion&fontSize=60&fontColor=fff&animation=twinkling&fontAlignY=38&desc=Premium%20Saree%20E-Commerce%20Platform&descAlignY=60&descSize=20" width="100%"/>

<br/>

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)

<br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![GitHub last commit](https://img.shields.io/github/last-commit/shivansh-121/Mahajyoti-fashion-ecommerce?style=flat-square&color=brightgreen)](https://github.com/shivansh-121/Mahajyoti-fashion-ecommerce)
[![GitHub repo size](https://img.shields.io/github/repo-size/shivansh-121/Mahajyoti-fashion-ecommerce?style=flat-square&color=blue)](https://github.com/shivansh-121/Mahajyoti-fashion-ecommerce)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com)

<br/>

*A full-stack, feature-rich e-commerce web application for a premium Indian saree brand — built with ❤️ using Python Flask and a fully custom UI.*

<br/>

[🌐 Live Demo](#) · [🐛 Report a Bug](https://github.com/shivansh-121/Mahajyoti-fashion-ecommerce/issues) · [✨ Request Feature](https://github.com/shivansh-121/Mahajyoti-fashion-ecommerce/issues)

</div>

---

## 📸 Preview

<div align="center">

| 🏠 Homepage | 🛍️ Shop Page |
|:-----------:|:------------:|
| *Premium landing page with featured sarees* | *Dynamic product grid with real-time search & filters* |

| 🛒 Cart & Checkout | 👤 Admin Dashboard |
|:-----------------:|:-----------------:|
| *Sliding cart drawer with seamless checkout flow* | *Full order & product management panel* |

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🎨 Premium Frontend
- ✅ Glassmorphism & modern UI design
- ✅ Fully responsive — Mobile, Tablet & Desktop
- ✅ Smooth micro-animations & hover effects
- ✅ Sliding cart drawer with live badge
- ✅ Seamless checkout overlay (no page reloads)
- ✅ Real-time product search & filtering

</td>
<td width="50%">

### ⚙️ Robust Backend
- ✅ Secure user registration & login (bcrypt hashed passwords)
- ✅ Role-based access control (Admin vs. User)
- ✅ RESTful API architecture (`/api/*`)
- ✅ Cart persistence (localStorage + server sync)
- ✅ Complete order management system
- ✅ 45+ pre-seeded product catalog

</td>
</tr>
<tr>
<td width="50%">

### 🛠️ Admin Panel
- ✅ Manage products with image uploads (base64)
- ✅ View and update order status
- ✅ Customer account management
- ✅ Dashboard with analytics overview
- ✅ Enquiry tracking system

</td>
<td width="50%">

### 🔒 Security
- ✅ Environment-variable based secrets (never hardcoded)
- ✅ CORS protection with credentials support
- ✅ Password hashing with Flask-Bcrypt
- ✅ Rate limiting via Flask-Limiter
- ✅ `.gitignore` shields database & `.env` file

</td>
</tr>
</table>

---

## 🛠️ Technology Stack

<div align="center">

| Layer | Technology |
|:------|:-----------|
| **Backend** | Python 3.10+, Flask, SQLAlchemy, Flask-Login, Flask-Bcrypt, Flask-Limiter |
| **Database** | SQLite (dev) — easily swappable to MySQL / PostgreSQL |
| **Frontend** | HTML5, Vanilla CSS3 (custom design system), Vanilla JavaScript |
| **Auth** | Session-based authentication with role management |
| **Dev Tools** | Flask-CORS, python-dotenv, Flask-Mail |

</div>

---

## 📁 Project Structure

```
Mahajyoti-fashion-ecommerce/
│
├── 📄 App.py                  # Main Flask application & API routes
├── 📄 requirements.txt        # Python dependencies
├── 📄 .env.example            # Environment variable template
├── 📄 .gitignore              # Git ignore rules
│
├── 📁 templates/              # All HTML page templates
│   ├── Index.html             # Homepage (hero, featured products, cart)
│   ├── Shop.html              # Full product catalog with filters
│   ├── Product.html           # Individual product detail page
│   ├── about.html             # About the brand
│   ├── Contact.html           # Contact form & store info
│   ├── user_login.html        # Login page
│   ├── register.html          # Registration page
│   ├── account.html           # Customer account dashboard
│   ├── admin_dashboard.html   # Admin control panel
│   └── login_page.html        # Admin login
│
└── 📁 scripts/                # Utility & development scripts
    ├── seed_45_products.py    # Populate DB with 45 dummy products
    ├── drop_tables.py         # Reset database tables
    └── ...                    # Other helper scripts
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- `pip` package manager
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/shivansh-121/Mahajyoti-fashion-ecommerce.git
cd Mahajyoti-fashion-ecommerce
```

### 2. Set Up Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
# Copy the template
cp .env.example .env
```
Then open `.env` and set your values:
```env
SECRET_KEY=your_super_secret_key_here
ADMIN_PASSWORD=your_secure_admin_password
```

### 5. Run the Application
```bash
python App.py
```

The app will auto-create the database and seed an admin account on first run.

### 6. (Optional) Seed 45 Demo Products
```bash
python scripts/seed_45_products.py
```

---

## 🌐 Access the Application

| Page | URL |
|:-----|:----|
| 🏠 Main Website | http://127.0.0.1:5000 |
| 🛍️ Shop | http://127.0.0.1:5000/shop |
| 🔐 Admin Login | http://127.0.0.1:5000/admin-login |
| 👤 My Account | http://127.0.0.1:5000/account |

---

## 🔐 Default Admin Credentials

> ⚠️ **These are only the fallback defaults. Always set a strong password in your `.env` file before deploying!**

| Field | Value |
|:------|:------|
| **Email** | mahajyoti17@gmail.com |
| **Password** | *(set via `ADMIN_PASSWORD` in `.env`)* |

---

## 🤝 Contributing

Contributions are always welcome! Here's how:

1. **Fork** this repository
2. Create your feature branch: `git checkout -b feature/AmazingFeature`
3. Commit your changes: `git commit -m 'Add some AmazingFeature'`
4. Push to the branch: `git push origin feature/AmazingFeature`
5. Open a **Pull Request**

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">

## 👨‍💻 Author

**Shivansh**

[![GitHub](https://img.shields.io/badge/GitHub-shivansh--121-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/shivansh-121)

<br/>

*Built with passion for Mahajyoti Fashion — Surat's finest saree collection*

<br/>

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=100&section=footer" width="100%"/>

</div>
