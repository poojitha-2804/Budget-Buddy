import sqlite3

def init_db():
    # Connects to a local file database called 'troven_labs.db'
    conn = sqlite3.connect('troven_labs.db')
    cursor = conn.cursor()
    
    # 1. Create the travel_users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS travel_users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    ''')
    
    # 2. Create the Booking Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS booking (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            destination TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES travel_users(user_id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("🗄️ Local Tables ('travel_users' & 'booking') initialized successfully!")

if __name__ == '__main__':
    init_db()