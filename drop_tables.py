from App import db, app
from sqlalchemy import text

print("Connecting to database...")
with app.app_context():
    db.session.execute(text('DROP TABLE IF EXISTS cart_items'))
    db.session.execute(text('DROP TABLE IF EXISTS carts'))
    db.session.commit()
    print("✅ Tables 'cart_items' and 'carts' dropped.")
