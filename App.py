from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_required, current_user
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import datetime, timezone
from dotenv import load_dotenv
import os, base64, secrets, string

load_dotenv()

app = Flask(__name__)
# Fallback warning if no secret key is found in environment
if not os.environ.get("SECRET_KEY"):
    print("WARNING: No SECRET_KEY set in environment. Using a highly insecure fallback key for development only!")
app.config["SECRET_KEY"]              = os.environ.get("SECRET_KEY", "mj-local-dev-key-2025")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///mahajyoti.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024   # 16 MB uploads

db            = SQLAlchemy(app)
bcrypt        = Bcrypt(app)
CORS(app, supports_credentials=True)
login_manager = LoginManager(app)
login_manager.login_view = "admin_login_page"
limiter       = Limiter(get_remote_address, app=app, default_limits=["500 per day"])

# ════════════════════════════════════════════════════════════════
# MODELS
# ════════════════════════════════════════════════════════════════

class User(db.Model):
    __tablename__ = "users"
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(120), nullable=False)
    email         = db.Column(db.String(180), unique=True, nullable=False)
    phone         = db.Column(db.String(15))
    password_hash = db.Column(db.String(256))
    role          = db.Column(db.String(20), default="customer")
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    orders        = db.relationship("Order",   backref="customer", lazy=True)
    enquiries     = db.relationship("Enquiry", backref="user",     lazy=True)

    def set_password(self, p):   self.password_hash = bcrypt.generate_password_hash(p).decode("utf-8")
    def check_password(self, p): return bcrypt.check_password_hash(self.password_hash, p)
    def get_id(self):            return str(self.id)
    def is_admin(self):          return self.role == "admin"

    @property
    def is_authenticated(self): return True
    @property
    def is_anonymous(self):     return False

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "email": self.email,
            "phone": self.phone, "role": self.role, "is_active": self.is_active,
            "is_verified": True,
            "order_count": len(self.orders),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "recent_orders": [o.to_dict() for o in sorted(self.orders, key=lambda x: x.created_at, reverse=True)[:5]],
            "addresses": [a.to_dict() for a in getattr(self, "addresses", [])]
        }

class Category(db.Model):
    __tablename__ = "categories"
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(80), unique=True, nullable=False)
    parent_id     = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    
    subcategories = db.relationship("Category", backref=db.backref("parent", remote_side=[id]), lazy=True)

    def to_dict(self):
        return {
            "id": self.id, "name": self.name,
            "parent_id": self.parent_id,
            "subcategories": [s.to_dict() for s in self.subcategories]
        }


class Product(db.Model):
    __tablename__  = "products"
    id             = db.Column(db.Integer, primary_key=True)
    design_no      = db.Column(db.String(30),  unique=True, nullable=False)
    name           = db.Column(db.String(200), nullable=False)
    description    = db.Column(db.Text)
    mrp            = db.Column(db.Float, nullable=False)
    original_price = db.Column(db.Float)
    fabric         = db.Column(db.String(100), default="Dani Kundan")
    meters         = db.Column(db.Float, default=6.0)
    category_id    = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    occasion       = db.Column(db.String(80))
    colors         = db.Column(db.String(200))
    badge          = db.Column(db.String(50))
    stock          = db.Column(db.Integer, default=50)
    is_active      = db.Column(db.Boolean, default=True)
    is_featured    = db.Column(db.Boolean, default=False)
    image_data     = db.Column(db.Text)
    image_thumb    = db.Column(db.Text)
    created_at     = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    order_items    = db.relationship("OrderItem", backref="product", lazy=True)

    category       = db.relationship("Category", backref="products")

    def to_dict(self):
        return {
            "id": self.id, "design_no": self.design_no, "name": self.name,
            "description": self.description, "mrp": self.mrp,
            "original_price": self.original_price, "fabric": self.fabric,
            "meters": self.meters, "category": self.category.name if self.category else "",
            "category_id": self.category_id, "occasion": self.occasion,
            "colors": [c.strip() for c in (self.colors or "").split(",") if c.strip()],
            "badge": self.badge, "stock": self.stock, "is_active": self.is_active,
            "is_featured": self.is_featured,
            "image_data":  self.image_data  or "",
            "image_thumb": self.image_thumb or "",
            "created_at":  self.created_at.isoformat() if self.created_at else None,
        }


class CartItem(db.Model):
    __tablename__  = "cart_items"
    id             = db.Column(db.Integer, primary_key=True)
    user_id        = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    product_id     = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity       = db.Column(db.Integer, default=1, nullable=False)
    created_at     = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    product        = db.relationship("Product")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "product_id": self.product_id,
            "quantity": self.quantity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "product": self.product.to_dict() if self.product else None
        }


class Order(db.Model):
    __tablename__   = "orders"
    id              = db.Column(db.Integer, primary_key=True)
    order_number    = db.Column(db.String(20), unique=True)
    user_id         = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    shipping_method_id = db.Column(db.Integer, db.ForeignKey("shipping_methods.id"), nullable=True)
    guest_name      = db.Column(db.String(120))
    guest_email     = db.Column(db.String(180))
    guest_phone     = db.Column(db.String(15))
    address         = db.Column(db.String(400))
    total           = db.Column(db.Float, default=0)
    status          = db.Column(db.String(20), default="pending")
    payment_method  = db.Column(db.String(30), default="cod")
    payment_status  = db.Column(db.String(20), default="pending")
    tracking_number = db.Column(db.String(60))
    courier         = db.Column(db.String(60))
    notes           = db.Column(db.Text)
    admin_notes     = db.Column(db.Text)
    created_at      = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    items           = db.relationship("OrderItem", backref="order", lazy=True, cascade="all, delete-orphan")

    shipping_method = db.relationship("ShippingMethod", backref="orders")

    @property
    def customer_name(self):
        return self.guest_name or (self.customer.name if self.customer else "Guest")
    @property
    def customer_phone_val(self):
        return self.guest_phone or (self.customer.phone if self.customer else None)

    def to_dict(self):
        return {
            "id": self.id, "order_number": self.order_number,
            "status": self.status, "total": self.total,
            "customer_name": self.customer_name,
            "guest_name": self.guest_name, "guest_phone": self.guest_phone,
            "guest_email": self.guest_email,
            "payment_method": self.payment_method, "payment_status": self.payment_status,
            "tracking_number": self.tracking_number, "courier": self.courier,
            "address": self.address, "notes": self.notes, "admin_notes": self.admin_notes,
            "items": [i.to_dict() for i in self.items],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class OrderItem(db.Model):
    __tablename__ = "order_items"
    id            = db.Column(db.Integer, primary_key=True)
    order_id      = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id    = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=True)
    product_name  = db.Column(db.String(200), nullable=False)
    design_no     = db.Column(db.String(30))
    unit_price    = db.Column(db.Float, nullable=False)
    quantity      = db.Column(db.Integer, default=1)
    line_total    = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {"id": self.id, "product_id": self.product_id,
                "product_name": self.product_name, "design_no": self.design_no,
                "unit_price": self.unit_price, "quantity": self.quantity,
                "line_total": self.line_total}


class OTPVerification(db.Model):
    __tablename__ = "otp_verifications"
    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    field         = db.Column(db.String(20), nullable=False) # 'email' or 'phone' or 'name'
    new_value     = db.Column(db.String(180), nullable=False)
    code          = db.Column(db.String(6), nullable=False)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Enquiry(db.Model):
    __tablename__ = "enquiries"
    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    name          = db.Column(db.String(120), nullable=False)
    email         = db.Column(db.String(180))
    phone         = db.Column(db.String(15))
    message       = db.Column(db.Text, nullable=False)
    interest      = db.Column(db.String(80))
    is_read       = db.Column(db.Boolean, default=False)
    is_replied    = db.Column(db.Boolean, default=False)
    reply_text    = db.Column(db.Text)
    replied_at    = db.Column(db.DateTime)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email,
                "phone": self.phone, "message": self.message, "interest": self.interest,
                "is_read": self.is_read, "is_replied": self.is_replied,
                "reply_text": self.reply_text,
                "created_at": self.created_at.isoformat() if self.created_at else None}

class Address(db.Model):
    __tablename__ = "addresses"
    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title         = db.Column(db.String(50))   # e.g., 'Home', 'Work'
    name          = db.Column(db.String(120))  # Contact person at this address
    phone         = db.Column(db.String(15))   # Contact phone
    line1         = db.Column(db.String(200), nullable=False)
    line2         = db.Column(db.String(200))
    city          = db.Column(db.String(100), nullable=False)
    state         = db.Column(db.String(100), nullable=False)
    pincode       = db.Column(db.String(10), nullable=False)
    is_default    = db.Column(db.Boolean, default=False)
    
    user          = db.relationship("User", backref=db.backref("addresses", lazy=True))

    def to_dict(self):
        return {
            "id": self.id, "user_id": self.user_id,
            "title": self.title, "name": self.name, "phone": self.phone,
            "line1": self.line1, "line2": self.line2, "city": self.city,
            "state": self.state, "pincode": self.pincode, "is_default": self.is_default
        }


class PaymentMethod(db.Model):
    __tablename__ = "payment_methods"
    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    type          = db.Column(db.String(50), nullable=False)
    provider      = db.Column(db.String(50))
    account_number = db.Column(db.String(50))
    is_default    = db.Column(db.Boolean, default=False)

    user          = db.relationship("User", backref=db.backref("payment_methods", lazy=True))


class ProductVariation(db.Model):
    __tablename__ = "product_variations"
    id            = db.Column(db.Integer, primary_key=True)
    product_id    = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    name          = db.Column(db.String(100), nullable=False)
    value         = db.Column(db.String(100), nullable=False)
    price_adjustment = db.Column(db.Float, default=0.0)
    stock         = db.Column(db.Integer, default=0)

    product       = db.relationship("Product", backref=db.backref("variations", lazy=True))





class ShippingMethod(db.Model):
    __tablename__ = "shipping_methods"
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(120), unique=True, nullable=False)
    price         = db.Column(db.Float, nullable=False)
    description   = db.Column(db.String(200))


class Review(db.Model):
    __tablename__ = "reviews"
    id            = db.Column(db.Integer, primary_key=True)
    product_id    = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    rating        = db.Column(db.Integer, nullable=False)
    comment       = db.Column(db.Text)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    product       = db.relationship("Product", backref=db.backref("reviews", lazy=True))
    user          = db.relationship("User", backref=db.backref("reviews", lazy=True))


class Promotion(db.Model):
    __tablename__ = "promotions"
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(120), nullable=False)
    discount_value = db.Column(db.Float, nullable=False)
    category_id   = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    start_date    = db.Column(db.DateTime)
    end_date      = db.Column(db.DateTime)

    category      = db.relationship("Category", backref=db.backref("promotions", lazy=True))


@login_manager.user_loader
def load_user(uid): return User.query.get(int(uid))


# ════════════════════════════════════════════════════════════════
# PAGE ROUTES
# ════════════════════════════════════════════════════════════════

@app.route("/")
def home():             return render_template("Index.html")

@app.route("/favicon.ico")
def favicon():
    # Return 204 No Content for favicon to prevent 404 errors if it's missing
    return "", 204

@app.route("/shop")
def shop():             return render_template("Shop.html")

@app.route("/product")
def product():          return render_template("Product.html")

@app.route("/about")
def about():            return render_template("about.html")

@app.route("/contact")
def contact():          return render_template("Contact.html")

@app.route("/login")
def login_page():           return render_template("user_login.html")

@app.route("/register")
def register_page():        return render_template("register.html")

@app.route("/admin-login")
def admin_login_page():     return render_template("login_page.html")

@app.route("/admin-dashboard")
def admin_dashboard():      return render_template("admin_dashboard.html")



# ════════════════════════════════════════════════════════════════
# HELPER
# ════════════════════════════════════════════════════════════════

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            return jsonify({"success": False, "message": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated


# ════════════════════════════════════════════════════════════════
# AUTH API
# ════════════════════════════════════════════════════════════════

@app.route("/api/auth/register", methods=["POST"])
@limiter.limit("10 per hour")
def register():
    data  = request.get_json(silent=True) or {}
    name  = (data.get("name")  or "").strip()
    email = (data.get("email") or "").strip().lower()
    pwd   = data.get("password", "")
    if not name or not email or not pwd:
        return jsonify({"success": False, "message": "Name, email and password required"}), 422
    if len(pwd) < 8:
        return jsonify({"success": False, "message": "Password must be at least 8 characters"}), 422
    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email already registered"}), 409
    u = User(name=name, email=email, phone=data.get("phone", ""))
    u.set_password(pwd)
    db.session.add(u); db.session.commit()
    return jsonify({"success": True, "message": "Account created!", "user_id": u.id}), 201


@app.route("/api/auth/login", methods=["POST"])
@limiter.limit("20 per hour")
def login_api():
    from flask_login import login_user
    data  = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    pwd   = data.get("password", "")
    user  = User.query.filter_by(email=email).first()
    if not user or not user.check_password(pwd):
        return jsonify({"success": False, "message": "Invalid email or password"}), 401
    if not user.is_active:
        return jsonify({"success": False, "message": "Account deactivated"}), 403
    login_user(user, remember=data.get("remember", False))
    return jsonify({"success": True, "message": f"Welcome back, {user.name}!",
                    "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}})


@app.route("/api/auth/logout", methods=["POST"])
def logout_api():
    from flask_login import logout_user
    logout_user()
    return jsonify({"success": True, "message": "Logged out"})


@app.route("/api/auth/me", methods=["GET"])
def me():
    if not current_user.is_authenticated:
        return jsonify({"success": False, "message": "Not logged in"}), 401
    return jsonify({"success": True,
                    "user": {"id": current_user.id, "name": current_user.name,
                             "email": current_user.email, "role": current_user.role}})


@app.route("/api/checkout", methods=["POST"])
def checkout_api():
    from flask import request, jsonify
    data  = request.get_json(silent=True) or {}
    name  = data.get("name")
    phone = data.get("phone")
    city  = data.get("city")
    address = data.get("address")
    note  = data.get("note")
    items = data.get("items") or []

    if not name or not phone or not address or not items:
         return jsonify({"success": False, "message": "Missing required fields"}), 400

    import random, datetime
    order_no = f"MJ-{datetime.datetime.now().strftime('%Y%m%d%H%M')}-{random.randint(100,999)}"

    total = 0
    order_items = []
    for item in items:
         p = Product.query.get(item["id"])
         if p:
             # MRP is used for pricing
             item_total = p.mrp * item["qty"]
             total += item_total
             order_items.append(OrderItem(product_id=p.id, quantity=item["qty"], price=p.mrp))

    u_id = current_user.id if current_user.is_authenticated else None
    
    # Create Order object
    o = Order(
         order_number=order_no,
         user_id=u_id,
         guest_name=name,
         guest_email=current_user.email if u_id else None,
         guest_phone=phone,
         address=f"{address}, {city}",
         total=total,
         status="pending",
         payment_method="cod",
         notes=note
    )
    
    # Save to db
    db.session.add(o)
    db.session.commit()
    
    # Now save OrderItems (Order parent gets attached)
    for oi in order_items:
         oi.order_id = o.id
         db.session.add(oi)
    db.session.commit()

    return jsonify({"success": True, "message": "Order placed!", "order_number": order_no})


@app.route("/api/account/request-otp", methods=["POST"])
def request_otp():
    from flask import request, jsonify
    if not current_user.is_authenticated:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.get_json(silent=True) or {}
    field = data.get("field")
    new_value = data.get("new_value")

    if field not in ["email", "phone", "name"]:
        return jsonify({"success": False, "message": "Invalid field"}), 400
    if not new_value:
        return jsonify({"success": False, "message": "Value required"}), 400

    import random
    code = f"{random.randint(100000, 999999)}"

    otp = OTPVerification(
        user_id=current_user.id,
        field=field,
        new_value=new_value,
        code=code
    )
    db.session.add(otp)
    db.session.commit()

    print(f"\n[OTP ISSUED] User {current_user.email} requests update for '{field}' to '{new_value}'. Verification Code: {code}\n")

    return jsonify({"success": True, "message": "OTP issued. Check logs to verify to save."})


@app.route("/api/account/verify-otp", methods=["POST"])
def verify_otp():
    from flask import request, jsonify
    if not current_user.is_authenticated:
        return jsonify({"success": False, "message": "Login required"}), 401

    data = request.get_json(silent=True) or {}
    field = data.get("field")
    code = data.get("code")

    if not field or not code:
        return jsonify({"success": False, "message": "Field and Code required"}), 400

    otp = OTPVerification.query.filter_by(user_id=current_user.id, field=field, code=code).order_by(OTPVerification.created_at.desc()).first()

    if not otp:
        return jsonify({"success": False, "message": "Invalid OTP code"}), 400

    setattr(current_user, field, otp.new_value)
    db.session.commit()

    OTPVerification.query.filter_by(user_id=current_user.id, field=field).delete()
    db.session.commit()

    return jsonify({"success": True, "message": f"{field.capitalize()} updated successfully!"})


@app.route("/api/account/addresses", methods=["GET"])
@login_required
def get_addresses():
    addresses = Address.query.filter_by(user_id=current_user.id).order_by(Address.is_default.desc(), Address.id.desc()).all()
    return jsonify({"success": True, "addresses": [a.to_dict() for a in addresses]})

@app.route("/api/account/addresses", methods=["POST"])
@login_required
def add_address():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "Other").strip()
    name = (data.get("name") or current_user.name).strip()
    phone = (data.get("phone") or (current_user.phone or "")).strip()
    line1 = (data.get("line1") or "").strip()
    line2 = (data.get("line2") or "").strip()
    city = (data.get("city") or "").strip()
    state = (data.get("state") or "").strip()
    pincode = (data.get("pincode") or "").strip()
    is_default = data.get("is_default", False)

    if not line1 or not city or not state or not pincode:
        return jsonify({"success": False, "message": "Address line 1, city, state, and pincode are required"}), 400

    if is_default:
        Address.query.filter_by(user_id=current_user.id).update({"is_default": False})

    addr = Address(
        user_id=current_user.id, title=title, name=name, phone=phone,
        line1=line1, line2=line2, city=city, state=state, pincode=pincode,
        is_default=is_default
    )
    db.session.add(addr)
    db.session.commit()
    return jsonify({"success": True, "message": "Address added", "address": addr.to_dict()})

@app.route("/api/account/addresses/<int:add_id>", methods=["PUT"])
@login_required
def update_address(add_id):
    addr = Address.query.filter_by(id=add_id, user_id=current_user.id).first()
    if not addr:
        return jsonify({"success": False, "message": "Address not found"}), 404

    data = request.get_json(silent=True) or {}
    if "title" in data: addr.title = data.get("title").strip()
    if "name" in data: addr.name = data.get("name").strip()
    if "phone" in data: addr.phone = data.get("phone").strip()
    if "line1" in data: addr.line1 = data.get("line1").strip()
    if "line2" in data: addr.line2 = data.get("line2").strip()
    if "city" in data: addr.city = data.get("city").strip()
    if "state" in data: addr.state = data.get("state").strip()
    if "pincode" in data: addr.pincode = data.get("pincode").strip()
    
    if data.get("is_default"):
        Address.query.filter_by(user_id=current_user.id).update({"is_default": False})
        addr.is_default = True

    db.session.commit()
    return jsonify({"success": True, "message": "Address updated", "address": addr.to_dict()})

@app.route("/api/account/addresses/<int:add_id>", methods=["DELETE"])
@login_required
def delete_address(add_id):
    addr = Address.query.filter_by(id=add_id, user_id=current_user.id).first()
    if not addr:
        return jsonify({"success": False, "message": "Address not found"}), 404
    db.session.delete(addr)
    db.session.commit()
    return jsonify({"success": True, "message": "Address deleted"})


@app.route("/account")
@login_required
def account_dashboard():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("account.html", user=current_user, orders=orders)


# ════════════════════════════════════════════════════════════════
# CART API
# ════════════════════════════════════════════════════════════════

@app.route("/api/cart", methods=["GET"])
@login_required
def get_cart():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    return jsonify({"success": True, "cart": [item.to_dict() for item in items]})

@app.route("/api/cart", methods=["POST"])
@login_required
def update_cart():
    data = request.json
    if not data or "product_id" not in data or "quantity" not in data:
        return jsonify({"success": False, "message": "Invalid data"}), 400

    pid = data["product_id"]
    qty = data["quantity"]

    item = CartItem.query.filter_by(user_id=current_user.id, product_id=pid).first()
    if item:
        if qty <= 0:
            db.session.delete(item)
        else:
            item.quantity = qty
    elif qty > 0:
        item = CartItem(user_id=current_user.id, product_id=pid, quantity=qty)
        db.session.add(item)

    db.session.commit()
    return jsonify({"success": True, "message": "Cart updated"})

@app.route("/api/cart/sync", methods=["POST"])
@login_required
def sync_cart():
    data = request.json
    if not data or "items" not in data:
        return jsonify({"success": False, "message": "Invalid data"}), 400

    # Clear existing cart items for the user
    CartItem.query.filter_by(user_id=current_user.id).delete()

    for item_data in data["items"]:
        try:
            pid = item_data.get("id") or item_data.get("product_id")
            qty = item_data.get("qty") or item_data.get("quantity")
            if pid and qty and qty > 0:
                item = CartItem(user_id=current_user.id, product_id=pid, quantity=qty)
                db.session.add(item)
        except (KeyError, TypeError, AttributeError):
            continue

    db.session.commit()
    return jsonify({"success": True, "message": "Cart synced"})

@app.route("/api/cart/<int:pid>", methods=["DELETE"])
@login_required
def delete_cart_item(pid):
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=pid).first()
    if item:
        db.session.delete(item)
        db.session.commit()
    return jsonify({"success": True, "message": "Item removed"})


# ════════════════════════════════════════════════════════════════
# PUBLIC PRODUCT API
# ════════════════════════════════════════════════════════════════

@app.route("/api/products", methods=["GET"])
def get_products():
    q         = request.args.get("q", "")
    category  = request.args.get("category", "")
    max_price = request.args.get("max_price", type=float)
    query     = Product.query.filter_by(is_active=True)
    if category:  query = query.filter_by(category=category)
    if max_price: query = query.filter(Product.mrp <= max_price)
    if q:
        query = query.filter(db.or_(Product.name.ilike(f"%{q}%"),
                                    Product.design_no.ilike(f"%{q}%")))
    products = query.order_by(Product.is_featured.desc(), Product.id).all()
    return jsonify({"success": True, "products": [p.to_dict() for p in products], "total": len(products)})


@app.route("/api/products/<int:pid>", methods=["GET"])
def get_product(pid):
    p = Product.query.filter_by(id=pid, is_active=True).first()
    if not p: return jsonify({"success": False, "message": "Not found"}), 404
    return jsonify({"success": True, "product": p.to_dict()})


# ════════════════════════════════════════════════════════════════
# ORDERS API
# ════════════════════════════════════════════════════════════════

@app.route("/api/orders", methods=["POST"])
@limiter.limit("30 per hour")
def place_order():
    data  = request.get_json(silent=True) or {}
    items = data.get("items", [])
    cust  = data.get("customer", {})
    if not items:
        return jsonify({"success": False, "message": "Cart is empty"}), 422
    if not cust.get("name") or not cust.get("phone"):
        return jsonify({"success": False, "message": "Name and phone required"}), 422
    suffix  = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
    ord_num = f"MJ-{datetime.now(timezone.utc).year}-{suffix}"
    addr    = data.get("address", {})
    order   = Order(
        order_number   = ord_num,
        user_id        = current_user.id if current_user.is_authenticated else None,
        guest_name     = cust.get("name"), guest_phone = cust.get("phone"),
        guest_email    = cust.get("email", ""),
        address        = ", ".join(filter(None, [addr.get("line1",""), addr.get("city","Surat"), addr.get("state","Gujarat"), addr.get("pincode","")])),
        payment_method = data.get("payment_method", "cod"),
        notes          = data.get("notes", ""),
    )
    db.session.add(order); db.session.flush()
    total = 0.0
    for item_data in items:
        p   = Product.query.get(item_data.get("product_id"))
        qty = int(item_data.get("qty", 1))
        if not p or not p.is_active:
            db.session.rollback()
            return jsonify({"success": False, "message": f"Product not found"}), 422
        if p.stock < qty:
            db.session.rollback()
            return jsonify({"success": False, "message": f"Only {p.stock} units of '{p.name}' available"}), 422
        line = float(p.mrp) * qty; total += line; p.stock -= qty
        db.session.add(OrderItem(order_id=order.id, product_id=p.id,
                                 product_name=p.name, design_no=p.design_no,
                                 unit_price=float(p.mrp), quantity=qty, line_total=line))
    order.total = total; db.session.commit()
    wa  = f"https://wa.me/919377700045?text=New+Order+{ord_num}+from+{cust.get('name')}+Total+%E2%82%B9{total:.0f}"
    return jsonify({"success": True, "message": f"Order {ord_num} placed!", "order_number": ord_num,
                    "total": total, "whatsapp_url": wa}), 201


@app.route("/api/orders/track", methods=["GET"])
def track_order():
    num   = request.args.get("order_number", "").upper()
    phone = request.args.get("phone", "")
    if not num: return jsonify({"success": False, "message": "Order number required"}), 422
    order = Order.query.filter_by(order_number=num).first()
    if not order: return jsonify({"success": False, "message": "Order not found"}), 404
    return jsonify({"success": True, "order": order.to_dict()})


@app.route("/api/my-orders", methods=["GET"])
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return jsonify({"success": True, "orders": [o.to_dict() for o in orders]})


# ════════════════════════════════════════════════════════════════
# ENQUIRIES API
# ════════════════════════════════════════════════════════════════

@app.route("/api/enquiries", methods=["POST"])
@limiter.limit("10 per hour")
def submit_enquiry():
    data    = request.get_json(silent=True) or {}
    name    = (data.get("name")    or "").strip()
    message = (data.get("message") or "").strip()
    if not name or not message:
        return jsonify({"success": False, "message": "Name and message required"}), 422
    enq = Enquiry(user_id=current_user.id if current_user.is_authenticated else None,
                  name=name, email=data.get("email",""), phone=data.get("phone",""),
                  message=message, interest=data.get("interest","General Enquiry"))
    db.session.add(enq); db.session.commit()
    return jsonify({"success": True, "message": "Thank you! We'll get back to you soon.", "id": enq.id}), 201


# ════════════════════════════════════════════════════════════════
# ADMIN — DASHBOARD STATS
# ════════════════════════════════════════════════════════════════

@app.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def admin_dashboard_api():
    from datetime import timedelta
    now   = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week  = today - timedelta(days=7)
    month = today - timedelta(days=30)

    total_rev = db.session.query(db.func.sum(Order.total)).filter(
        Order.status.notin_(["cancelled"])).scalar() or 0
    month_rev = db.session.query(db.func.sum(Order.total)).filter(
        Order.status.notin_(["cancelled"]), Order.created_at >= month).scalar() or 0

    status_counts = dict(db.session.query(Order.status, db.func.count(Order.id)).group_by(Order.status).all())
    recent = Order.query.order_by(Order.created_at.desc()).limit(10).all()

    return jsonify({
        "success": True,
        "stats": {
            "orders": {
                "total":    Order.query.count(),
                "today":    Order.query.filter(Order.created_at >= today).count(),
                "week":     Order.query.filter(Order.created_at >= week).count(),
                "pending":  Order.query.filter_by(status="pending").count(),
                "by_status": status_counts,
            },
            "revenue":   {"total": float(total_rev), "month": float(month_rev)},
            "customers": {
                "total":         User.query.filter_by(role="customer").count(),
                "new_this_week": User.query.filter(User.created_at >= week, User.role == "customer").count(),
            },
            "products": {
                "total":       Product.query.filter_by(is_active=True).count(),
                "low_stock":   Product.query.filter(Product.stock <= 5,  Product.is_active == True).count(),
                "out_of_stock":Product.query.filter(Product.stock == 0,  Product.is_active == True).count(),
            },
            "enquiries": {"unread": Enquiry.query.filter_by(is_read=False).count()},
        },
        "recent_orders": [o.to_dict() for o in recent],
    })


# ════════════════════════════════════════════════════════════════
# ADMIN — ORDERS
# ════════════════════════════════════════════════════════════════

@app.route("/api/admin/orders", methods=["GET"])
@admin_required
def admin_orders():
    status = request.args.get("status", "")
    q      = request.args.get("q", "")
    page   = request.args.get("page", 1, type=int)
    query  = Order.query
    if status: query = query.filter_by(status=status)
    if q:
        query = query.filter(db.or_(
            Order.order_number.ilike(f"%{q}%"),
            Order.guest_name.ilike(f"%{q}%"),
            Order.guest_phone.ilike(f"%{q}%"),
        ))
    pag    = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return jsonify({"success": True, "orders": [o.to_dict() for o in pag.items],
                    "total": pag.total, "pages": pag.pages})


@app.route("/api/admin/orders/<int:oid>", methods=["GET"])
@admin_required
def admin_order_detail(oid):
    o = Order.query.get_or_404(oid)
    return jsonify({"success": True, "order": o.to_dict()})


@app.route("/api/admin/orders/<int:oid>/status", methods=["PUT"])
@admin_required
def update_order_status(oid):
    order = Order.query.get_or_404(oid)
    data  = request.get_json(silent=True) or {}
    valid = ["pending","confirmed","processing","shipped","delivered","cancelled","refunded"]
    ns    = data.get("status","")
    if ns not in valid:
        return jsonify({"success": False, "message": "Invalid status"}), 422
    order.status  = ns
    if "tracking_number" in data: order.tracking_number = data["tracking_number"]
    if "courier"         in data: order.courier          = data["courier"]
    if "admin_notes"     in data: order.admin_notes      = data["admin_notes"]
    if "payment_status"  in data: order.payment_status   = data["payment_status"]
    db.session.commit()
    return jsonify({"success": True, "message": f"Order updated to {ns}", "order": order.to_dict()})


# ════════════════════════════════════════════════════════════════
# ADMIN — PRODUCTS  (with base64 image upload)
# ════════════════════════════════════════════════════════════════

@app.route("/api/admin/categories", methods=["GET"])
@admin_required
def admin_categories():
    cats = Category.query.all()
    return jsonify({"success": True, "categories": [c.to_dict() for c in cats]})


@app.route("/api/admin/products", methods=["GET", "POST"])
@admin_required
def admin_products():
    if request.method == "GET":
        q   = request.args.get("q", "")
        cat_id = request.args.get("category_id", type=int)
        stock  = request.args.get("stock_status", "")
        
        qry = Product.query
        if q: qry = qry.filter(db.or_(Product.name.ilike(f"%{q}%"), Product.design_no.ilike(f"%{q}%")))
        if cat_id: qry = qry.filter(Product.category_id == cat_id)
        if stock == "out":     qry = qry.filter(Product.stock == 0)
        elif stock == "low":   qry = qry.filter(Product.stock > 0, Product.stock <= 5)
        
        prods = qry.order_by(Product.created_at.desc()).all()
        return jsonify({"success": True, "products": [p.to_dict() for p in prods], "total": len(prods)})

    # POST — check if multipart (file upload) or JSON
    if request.content_type and "multipart" in request.content_type:
        data = request.form
        image_file = request.files.get("image")
        image_data = None
        if image_file and image_file.filename:
            raw       = image_file.read()
            mime      = image_file.content_type or "image/jpeg"
            image_data = f"data:{mime};base64,{base64.b64encode(raw).decode()}"
    else:
        data       = request.get_json(silent=True) or {}
        image_data = data.get("image_data")   # base64 string from JS

    if not data.get("design_no") or not data.get("name") or not data.get("mrp"):
        return jsonify({"success": False, "message": "design_no, name, and mrp required"}), 422
    if Product.query.filter_by(design_no=data["design_no"]).first():
        return jsonify({"success": False, "message": "Design number already exists"}), 409

    p = Product(
        design_no      = data["design_no"],
        name           = data["name"],
        description    = data.get("description",""),
        mrp            = float(data["mrp"]),
        original_price = float(data["original_price"]) if data.get("original_price") else None,
        fabric         = data.get("fabric","Dani Kundan"),
        meters         = float(data.get("meters", 6)),
        category_id    = int(data.get("category_id")) if data.get("category_id") else None,
        occasion       = data.get("occasion",""),
        colors         = data.get("colors",""),
        badge          = data.get("badge","") or None,
        stock          = int(data.get("stock", 50)),
        is_featured    = str(data.get("is_featured","false")).lower() in ("true","1","on"),
        is_active      = str(data.get("is_active","true")).lower()    in ("true","1","on"),
        image_data     = image_data,
        image_thumb    = image_data,   # use same for now
    )
    db.session.add(p); db.session.commit()
    return jsonify({"success": True, "product": p.to_dict()}), 201


@app.route("/api/admin/products/<int:pid>", methods=["GET", "PUT", "DELETE"])
@admin_required
def admin_product_detail(pid):
    p = Product.query.get_or_404(pid)

    if request.method == "GET":
        return jsonify({"success": True, "product": p.to_dict()})

    if request.method == "DELETE":
        p.is_active = False; db.session.commit()
        return jsonify({"success": True, "message": "Product hidden"})

    # PUT — support both multipart and JSON
    if request.content_type and "multipart" in request.content_type:
        data       = request.form
        image_file = request.files.get("image")
        if image_file and image_file.filename:
            raw  = image_file.read()
            mime = image_file.content_type or "image/jpeg"
            p.image_data  = f"data:{mime};base64,{base64.b64encode(raw).decode()}"
            p.image_thumb = p.image_data
    else:
        data = request.get_json(silent=True) or {}
        if data.get("image_data"): p.image_data = data["image_data"]; p.image_thumb = data["image_data"]

    for field in ["name","description","fabric","occasion","colors","badge"]:
        if field in data: setattr(p, field, data[field])
    if "category_id" in data:
        p.category_id = int(data["category_id"]) if data["category_id"] else None
    for field in ["mrp","original_price"]:
        if field in data and data[field]: setattr(p, field, float(data[field]))
    if "meters"     in data and data["meters"]:  p.meters     = float(data["meters"])
    if "stock"      in data and data["stock"]:   p.stock      = int(data["stock"])
    if "is_active"  in data:  p.is_active   = str(data["is_active"]).lower()  in ("true","1","on")
    if "is_featured"in data:  p.is_featured = str(data["is_featured"]).lower()in ("true","1","on")
    db.session.commit()
    return jsonify({"success": True, "product": p.to_dict()})


# ════════════════════════════════════════════════════════════════
# ADMIN — USERS / CUSTOMERS
# ════════════════════════════════════════════════════════════════

@app.route("/api/admin/users", methods=["GET"])
@admin_required
def admin_users():
    q    = request.args.get("q","")
    role = request.args.get("role","")
    page = request.args.get("page", 1, type=int)
    qry  = User.query
    if role: qry = qry.filter_by(role=role)
    if q:
        qry = qry.filter(db.or_(User.name.ilike(f"%{q}%"), User.email.ilike(f"%{q}%"),
                                 User.phone.ilike(f"%{q}%")))
    pag = qry.order_by(User.created_at.desc()).paginate(page=page, per_page=25, error_out=False)
    return jsonify({"success": True, "users": [u.to_dict() for u in pag.items],
                    "total": pag.total, "pages": pag.pages})


@app.route("/api/admin/users/<int:uid>", methods=["GET"])
@admin_required
def admin_user_detail(uid):
    u = User.query.get_or_404(uid)
    return jsonify({"success": True, "user": u.to_dict()})


@app.route("/api/admin/users/<int:uid>/toggle", methods=["PUT"])
@admin_required
def toggle_user(uid):
    u = User.query.get_or_404(uid)
    if u.is_admin(): return jsonify({"success": False, "message": "Cannot deactivate admin"}), 403
    u.is_active = not u.is_active; db.session.commit()
    return jsonify({"success": True, "message": "active" if u.is_active else "deactivated"})


# ════════════════════════════════════════════════════════════════
# ADMIN — ENQUIRIES
# ════════════════════════════════════════════════════════════════

@app.route("/api/admin/enquiries", methods=["GET"])
@admin_required
def admin_enquiries():
    page  = request.args.get("page", 1, type=int)
    unread = request.args.get("unread","")
    qry   = Enquiry.query
    if unread == "true": qry = qry.filter_by(is_read=False)
    pag   = qry.order_by(Enquiry.created_at.desc()).paginate(page=page, per_page=25, error_out=False)
    return jsonify({"success": True, "enquiries": [e.to_dict() for e in pag.items],
                    "total": pag.total})


@app.route("/api/admin/enquiries/<int:eid>/read", methods=["PUT"])
@admin_required
def mark_enquiry_read(eid):
    e = Enquiry.query.get_or_404(eid)
    e.is_read = True; db.session.commit()
    return jsonify({"success": True})


@app.route("/api/admin/enquiries/<int:eid>/reply", methods=["POST"])
@admin_required
def reply_enquiry(eid):
    e    = Enquiry.query.get_or_404(eid)
    data = request.get_json(silent=True) or {}
    text = (data.get("reply") or "").strip()
    if not text: return jsonify({"success": False, "message": "Reply text required"}), 422
    e.reply_text = text; e.is_replied = True
    e.replied_at = datetime.now(timezone.utc); e.is_read = True
    db.session.commit()
    return jsonify({"success": True, "message": "Reply saved"})


# ════════════════════════════════════════════════════════════════
# SEED
# ════════════════════════════════════════════════════════════════

def seed_initial_data():
    if not User.query.filter_by(role="admin").first():
        admin = User(name="Mahajyoti Admin", email="mahajyoti17@gmail.com",
                     phone="9377700045", role="admin")
        admin_pwd = os.environ.get("ADMIN_PASSWORD", "changeme_in_production")
        if not os.environ.get("ADMIN_PASSWORD"):
            print("WARNING: No ADMIN_PASSWORD set in environment. Using insecure default 'changeme_in_production'")
            
        admin.set_password(admin_pwd)
        db.session.add(admin)
        print(" Admin created")

    if not Category.query.first():
        cat_daily = Category(name="Daily Wear")
        cat_festive = Category(name="Festive")
        db.session.add_all([cat_daily, cat_festive])
        db.session.commit()

    if not Product.query.first():
        cat_daily = Category.query.filter_by(name="Daily Wear").first()
        cat_festive = Category.query.filter_by(name="Festive").first()
        sample = [
            Product(design_no="D.NO. 21804", name="Pink Floral Bloom", mrp=400, original_price=500, fabric="Dani Kundan", meters=6, category_id=cat_daily.id if cat_daily else None, occasion="Casual", colors="Pink,Red,White", badge="New Arrival", stock=50, is_featured=True, description="Vibrant pink base with floral print and red contrast border."),
            Product(design_no="D.NO. 21782", name="Maroon Blossom", mrp=400, original_price=500, fabric="Dani Kundan", meters=6, category_id=cat_festive.id if cat_festive else None, occasion="Festive", colors="Maroon,White,Pink", badge="Bestseller", stock=40, is_featured=True, description="Rich maroon with all-over white floral motif and geometric pallu."),
            Product(design_no="D.NO. 2398", name="Lavender Garden", mrp=400, original_price=None, fabric="Dani Kundan", meters=6, category_id=cat_festive.id if cat_festive else None, occasion="Puja", colors="Lavender,Pink,Green", badge="Festive Pick", stock=35, is_featured=True, description="Soft lavender with multicolour floral print and zari border."),
            Product(design_no="D.NO. 21787", name="Wine Daisy", mrp=400, original_price=500, fabric="Dani Kundan", meters=6, category_id=cat_daily.id if cat_daily else None, occasion="Casual", colors="Wine,White,Orange", badge="Sale", stock=30, is_featured=True, description="Deep wine base with bold white daisy prints."),
            Product(design_no="D.NO. 21770", name="Lilac Floral Grace", mrp=400, original_price=None, fabric="Dani Kundan", meters=6, category_id=cat_daily.id if cat_daily else None, occasion="Casual", colors="Lilac,Purple,Green", badge="New Arrival", stock=45, is_featured=True, description="Dreamy lilac with floral clusters and lace border."),
        ]
        db.session.add_all(sample)
        print(" Sample products added")
    db.session.commit()


with app.app_context():
    try:
        db.create_all()
        seed_initial_data()
    except Exception as e:
        print(f" Database initialization failed: {e}")
        print(" Please verify your .env file credentials and MySQL server status.")

if __name__ == "__main__":
    print("\n Mahajyoti Fashion server starting...")
    print("   Home:      http://localhost:5000/")
    print("   Shop:      http://localhost:5000/shop")
    print("   About:     http://localhost:5000/about")
    print("   Contact:   http://localhost:5000/contact")
    print("   Product:   http://localhost:5000/product")
    print("   Admin:     http://localhost:5000/admin-dashboard")
    print("   API:       http://localhost:5000/api/products\n")
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=True)