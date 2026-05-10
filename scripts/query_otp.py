from App import app, db, OTPVerification
import sys

with app.app_context():
    # Query latest
    otp = OTPVerification.query.order_by(OTPVerification.created_at.desc()).first()
    if otp:
        print(f"OTP_CODE:{otp.code}")
    else:
        print("OTP_CODE:NOT_FOUND")
