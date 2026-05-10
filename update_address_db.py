from App import app, db

with app.app_context():
    try:
        db.session.execute(db.text("ALTER TABLE addresses ADD COLUMN title VARCHAR(50);"))
        print("Added title")
    except Exception as e:
        print("Warning title:", e)
    try:
        db.session.execute(db.text("ALTER TABLE addresses ADD COLUMN name VARCHAR(120);"))
        print("Added name")
    except Exception as e:
        print("Warning name:", e)
    try:
        db.session.execute(db.text("ALTER TABLE addresses ADD COLUMN phone VARCHAR(15);"))
        print("Added phone")
    except Exception as e:
        print("Warning phone:", e)
        
    db.session.commit()
    print("Database altered.")
