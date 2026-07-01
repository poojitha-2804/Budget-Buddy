def send_local_notification(user_name: str, destination: str, amount: float):
    """Simulates sending a notification packet upon a successful booking."""
    print("\n" + "="*40)
    print("🔔 [LOCAL NOTIFICATION SYSTEM]")
    print(f"To: {user_name}")
    print(f"Subject: Booking Confirmation for {destination}!")
    print(f"Message: Thank you for booking with Troven Labs. ${amount} processed.")
    print("="*40 + "\n")