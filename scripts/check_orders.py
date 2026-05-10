from App import app, db, Order, User

with app.app_context():
    orders = Order.query.all()
    print(f"Total Orders found: {len(orders)}")
    for o in orders:
        print(f"Order: {o.order_number} | Details: User ID={o.user_id}, Total={o.total}, Status={o.status}, Guest Name={o.guest_name}")
        for item in o.items:
             print(f"    -> Item: Product ID={item.product_id}, Qty={item.quantity}, Price={item.price}")
