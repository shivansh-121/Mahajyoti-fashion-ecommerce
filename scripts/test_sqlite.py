import os
from App import app, db, User

log_file = "test_out2.txt"

with open(log_file, "w", encoding="utf-8") as f:
    f.write("Testing database connection using App.py context...\n")
    with app.app_context():
        try:
            # Check if we can query users
            count = User.query.count()
            f.write(f"Success! Connected to database.\n")
            f.write(f"Total Users in DB: {count}\n")
        except Exception as e:
            f.write(f"Error: {e}\n")

print(f"Results written to {log_file}")
