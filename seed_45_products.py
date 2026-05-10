import os
import base64
import random
import time
from App import app, db, Product, Category

IMAGES_DIR = os.environ.get("SEED_IMAGES_DIR", "images/seed_data")
IMAGE_FILES = [
    "saree_red_festive_1778390285113.png",
    "saree_blue_floral_1778390300805.png",
    "saree_green_silk_1778390316027.png",
    "saree_pink_pastel_1778390330695.png",
    "saree_yellow_cotton_1778390346234.png"
]

b64_images = []
for f in IMAGE_FILES:
    path = os.path.join(IMAGES_DIR, f)
    if os.path.exists(path):
        with open(path, "rb") as img_file:
            b64_data = base64.b64encode(img_file.read()).decode('utf-8')
            b64_images.append(f"data:image/png;base64,{b64_data}")

if not b64_images:
    print("WARNING: No seed images found in", IMAGES_DIR)
    print("Products will be seeded without images. Provide images in this directory to seed with images.")

fabrics = ["Dani Kundan", "Georgette", "Banarasi Silk", "Kanjeevaram Silk", "Cotton Silk", "Organza", "Chiffon", "Linen"]
occasions = ["Festive", "Casual", "Wedding", "Party Wear", "Daily Wear", "Puja"]
badges = ["New Arrival", "Bestseller", "Trending", "Sale", "Limited Edition", ""]

colors_pool = ["Red", "Pink", "Blue", "Green", "Yellow", "Maroon", "Purple", "White", "Black", "Orange", "Peach"]

def generate_products():
    with app.app_context():
        # Clean existing products
        Product.query.delete()
        db.session.commit()
        
        cat_daily = Category.query.filter_by(name="Daily Wear").first()
        cat_festive = Category.query.filter_by(name="Festive").first()
        categories = [cat_daily.id if cat_daily else None, cat_festive.id if cat_festive else None]
        
        products = []
        for i in range(1, 46): # 45 products
            fabric = random.choice(fabrics)
            occasion = random.choice(occasions)
            badge = random.choice(badges)
            
            c1, c2 = random.sample(colors_pool, 2)
            colors = f"{c1},{c2}"
            
            mrp = float(random.choice([499, 599, 799, 999, 1299, 1499, 1999, 2499]))
            original_price = mrp + float(random.choice([200, 300, 500, 1000])) if random.random() > 0.3 else None
            
            name = f"{c1} {fabric} Saree for {occasion}"
            design_no = f"D.NO. {int(time.time()) + i * 100}"
            description = f"Experience the elegance of this beautiful {c1.lower()} {fabric.lower()} saree. Perfect for {occasion.lower()}, this piece features intricate detailing and a comfortable drape. It comes with an unstitched blouse piece. Care: Dry clean only."
            
            img = b64_images[i % len(b64_images)] if b64_images else None
            
            p = Product(
                design_no=design_no,
                name=name,
                description=description,
                mrp=mrp,
                original_price=original_price,
                fabric=fabric,
                meters=6.0,
                category_id=random.choice(categories),
                occasion=occasion,
                colors=colors,
                badge=badge,
                stock=random.randint(10, 100),
                is_active=True,
                is_featured=(i <= 8),
                image_data=img,
                image_thumb=img
            )
            products.append(p)
            
        db.session.add_all(products)
        db.session.commit()
        print(f"Successfully seeded {len(products)} products with images!")

if __name__ == "__main__":
    generate_products()
