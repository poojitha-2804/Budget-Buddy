import sqlite3
from database import init_db
from notifications import send_local_notification
from budget_buddy import BudgetBuddy # Your machine learning brain from earlier

def add_user(name: str, email: str) -> int:
    conn = sqlite3.connect('troven_labs.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO travel_users (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        cursor.execute("SELECT user_id FROM travel_users WHERE email = ?", (email,))
        return cursor.fetchone()[0]
    finally:
        conn.close()

def make_booking(user_id: int, user_name: str, destination: str, amount: float):
    conn = sqlite3.connect('troven_labs.db')
    cursor = conn.cursor()
    
    # Save transaction to local DB
    cursor.execute("INSERT INTO booking (user_id, destination, amount) VALUES (?, ?, ?)", 
                   (user_id, destination, amount))
    conn.commit()
    conn.close()
    
    # Trigger the simulation alert
    send_local_notification(user_name, destination, amount)

def run_troven_labs():
    # Setup database layout
    init_db()
    
    # Add a mock user and process a booking
    uid = add_user("Vpooj", "vpooj@example.com")
    make_booking(uid, "Vpooj", "Paris Vacation Package", 2450.00)
    
    print("🌟 Process complete without cloud dependencies.")

if __name__ == '__main__':
    run_troven_labs()