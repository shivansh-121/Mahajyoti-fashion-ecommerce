from App import app, db
from sqlalchemy import inspect

print("# Database Schema Visualization (Structure)")
print("\nBelow is the structure of all tables and columns defined in your code.\n")

with app.app_context():
    # We will inspect the SQLAlchemy models directly on classes static definitions
    from App import User, Product, Category, Order, Address, PaymentMethod, ProductVariation, Cart, CartItem, ShippingMethod, Review, Promotion

    models = [
        (User, "Users (`users`)"),
        (Category, "Categories (`categories`)"),
        (Product, "Products (`products`)"),
        (Order, "Orders (`orders`)"),
        (Address, "Addresses (`addresses`)"),
        (PaymentMethod, "Payment Methods (`payment_methods`)"),
        (ProductVariation, "Product Variations (`product_variations`)"),
        (Cart, "Carts (`carts`)"),
        (CartItem, "Cart Items (`cart_items`)"),
        (ShippingMethod, "Shipping Methods (`shipping_methods`)"),
        (Review, "Reviews (`reviews`)"),
        (Promotion, "Promotions (`promotions`)")
    ]

    for model, title in models:
        print(f"## {title}")
        print("| Column Name | Type | Primary Key | Nullable | Foreign Key |")
        print("| --- | --- | --- | --- | --- |")
        
        for col in model.__table__.columns:
            # Extract Foreign Keys
            fks = [f"{fk.column.table.name}.{fk.column.name}" for fk in col.foreign_keys]
            fk_str = ", ".join(fks) if fks else ""
            
            print(f"| {col.name} | {col.type} | {col.primary_key} | {col.nullable} | {fk_str} |")
        print("\n")

print("\n### 💡 Running the Site")
print("Once your MySQL server is running and configured in `.env`, running the site will automatically create these tables and seed initial sample data.")
