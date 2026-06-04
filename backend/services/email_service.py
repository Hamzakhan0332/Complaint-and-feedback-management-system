def send_email_notification(to_email: str, subject: str, body: str):
    """Simulates sending an email notification, printing details to server stdout logs."""
    print("---------------------------------------------")
    print(f"[EMAIL ALERT] To: {to_email}")
    print(f"[EMAIL ALERT] Subject: {subject}")
    print(f"[EMAIL ALERT] Message:\n{body}")
    print("---------------------------------------------")
