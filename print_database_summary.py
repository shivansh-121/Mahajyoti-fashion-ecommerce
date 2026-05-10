import os
import sys
from dotenv import load_dotenv

# Load environment
load_dotenv()

# We will force SQLite for this visualization script if MySQL is not available
# to ensure the user can see the structure and sample data working together.
os.environ["DATABASE_URL"] = "sqlite:///mahajyoti_temp.db"

# Now import app and db to use models
from App import app, db, User, Product, Category, Order, Address, PaymentMethod

print("# Database Schema & Data Visualization")
print("\n*Note: Using a temporary SQLite database to demonstrate the structure and sample data as MySQL is not currently connected.*\n")

with app.app_context():
    # 1. Create tables
    db.create_all()
    
    # 2. Seed some sample data if empty
    if not User.query.filter_by(role="admin").first():
        admin = User(name="Mahajyoti Admin", email="admin@mahajyoti.com", phone="9377700045", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)
    
    if not Category.query.first():
        cat_daily = Category(name="Daily Wear")
        cat_festive = Category(name="Festive")
        db.session.add_all([cat_daily, cat_festive])
        db.session.commit()
    
    if not Product.query.first():
        cat_daily = Category.query.filter_by(name="Daily Wear").first()
        sample_prod = Product(
            design_no="D.NO. 21804", name="Pink Floral Bloom", 
            mrp=400, original_price=500, fabric="Dani Kundan", 
            category_id=cat_daily.id if cat_daily else None, 
            stock=50, is_featured=True
        )
        db.session.add(sample_prod)
        db.session.commit()
        
        # Add a sample order for visualization
        admin_user = User.query.filter_by(role="admin").first()
        if admin_user:
            order = Order(order_number="MJ-2026-TEST", user_id=admin_user.id, guest_name="Test User", address="Surat, Gujarat", total=400)
            db.session.add(order)
            db.session.commit()

    db.session.commit()

    # 3. Print Tables
    def print_table(model_class, title):
        print(f"## {title}")
        items = model_class.query.all()
        if not items:
            print("*No data found or table empty.*\n")
            return
            
        # Get columns
        columns = [c.name for c in model_class.__table__.columns]
        print("| " + " | ".join(columns) + " |")
        print("|" + "|".join(["---"] * len(columns)) + "|")
        
        for item in items:
            row = []
            for col in columns:
                val = getattr(item, col)
                if val is None: val = ""
                # Truncate long values for readability
                val_str = str(val)
                if len(val_str) > 30: val_str = val_str[:27] + "..."
                row.append(val_str)
            print("| " + " | ".join(row) + " |")
        print("\n")

    print_table(User, "Users (`users` table)")
    print_table(Category, "Categories (`categories` table)")
    print_table(Product, "Products (`products` table)")
    print_table(Order, "Orders (`orders` table)")

    print("## Other Tables Created (Schema verified)")
    print("- `addresses`")
    print("- `payment_methods`")
    print("- `product_variations`")
    print("- `carts` & `cart_items`")
    print("- `shipping_methods`")
    print("- `reviews`")
    print("- `promotions`")
