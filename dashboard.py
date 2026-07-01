import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import os

# ==========================================
# 1. APPLICATION SETUP & PAGE CONFIG
# ==========================================
st.set_page_config(page_title="Troven Labs Workspace", page_icon="💼", layout="wide")

st.title("💼 The Troven Labs: Enterprise Travel & Financial Analytics Workspace")
st.markdown("🔒 **Secure Internal Environment** | Production Analytics Engine Fueled by Authentic Kaggle Context")

st.divider()

CSV_FILE_PATH = "kaggle_travel_data.csv"
# Bypasses the locked system file by deploying a clean v2 database layout matrix
DB_FILE_PATH = "troven_labs_v2.db"

# ==========================================
# 2. DATA INFRASTRUCTURE SETUP & INGESTION
# ==========================================
def initialize_database_with_kaggle():
    # Fresh initialization sequence on the new database path
    if not os.path.exists(DB_FILE_PATH):
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        
        # Build Client Directory Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS travel_users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Build Complete Transaction Table with new columns included
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS booking (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                destination TEXT NOT NULL,
                sales_channel TEXT NOT NULL,
                trip_type TEXT NOT NULL,
                length_of_stay INTEGER NOT NULL,
                flight_duration REAL NOT NULL,
                base_amount REAL NOT NULL,
                tax_and_fees REAL NOT NULL,
                total_billing REAL NOT NULL,
                booking_date TEXT NOT NULL,
                purchase_lead INTEGER NOT NULL,
                flight_hour INTEGER NOT NULL,
                flight_day TEXT NOT NULL,
                wants_preferred_seat INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES travel_users(user_id),
                UNIQUE(user_id, destination, total_billing, booking_date)
            )
        ''')
        conn.commit()

        if os.path.exists(CSV_FILE_PATH):
            try:
                df = pd.read_csv(CSV_FILE_PATH, encoding='utf-8')
            except Exception:
                df = pd.read_csv(CSV_FILE_PATH, encoding='cp1252')
            
            df.columns = [col.strip() for col in df.columns]
            
            names_pool = ['Poojitha V.', 'Rahul Kumar', 'Ananya Sharma', 'Amit Reddy', 'Sneha Patel', 'Vikram Singh', 'Arjun Joshi', 'Divya Verma']
            for name in names_pool:
                email = f"{name.lower().replace(' ', '').replace('.', '')}@trovenlabs.com"
                cursor.execute("INSERT OR IGNORE INTO travel_users (name, email) VALUES (?, ?)", (name, email))

            # Ingest a clean baseline segment
            baseline_df = df.head(1500)
            start_date = pd.Timestamp('2026-01-01')

            for idx, row in baseline_df.iterrows():
                c_name = names_pool[idx % len(names_pool)]
                c_email = f"{c_name.lower().replace(' ', '').replace('.', '')}@trovenlabs.com"
                
                cursor.execute("SELECT user_id FROM travel_users WHERE email = ?", (c_email,))
                res = cursor.fetchone()
                if not res:
                    continue
                uid = res[0]

                dest = str(row.get('booking_origin', 'Unknown'))
                channel = str(row.get('sales_channel', 'Internet'))
                ttype = str(row.get('trip_type', 'RoundTrip'))
                stay = int(row.get('length_of_stay', 0))
                duration = float(row.get('flight_duration', 0.0))
                lead = int(row.get('purchase_lead', 0))
                hour = int(row.get('flight_hour', 0))
                day = str(row.get('flight_day', 'Monday'))
                seat = 1 if str(row.get('wants_preferred_seat', '0')) == '1' else 0

                base_cost = round((duration * 120.0) + (int(row.get('num_passengers', 1)) * 150.0), 2)
                tax = round(base_cost * 0.18, 2)
                total = base_cost + tax
                b_date = (start_date + pd.Timedelta(days=int(idx % 170))).strftime("%Y-%m-%d")

                try:
                    cursor.execute("""
                        INSERT INTO booking (user_id, destination, sales_channel, trip_type, length_of_stay, flight_duration, base_amount, tax_and_fees, total_billing, booking_date, purchase_lead, flight_hour, flight_day, wants_preferred_seat) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (uid, dest, channel, ttype, stay, duration, base_cost, tax, total, b_date, lead, hour, day, seat))
                except sqlite3.IntegrityError:
                    pass  
            conn.commit()
        conn.close()

if 'db_initialized' not in st.session_state:
    initialize_database_with_kaggle()
    st.session_state['db_initialized'] = True

# ==========================================
# 3. INTERACTIVE SIDEBAR & MANUAL ENTRY
# ==========================================
layout_col1, layout_col2 = st.columns([1, 2])

with layout_col1:
    st.header("📥 Direct Manual Intake")
    
    # Form A: Register New Profile Accounts
    st.subheader("👤 Client Profile Registry")
    with st.form("user_entry_form", clear_on_submit=True):
        input_name = st.text_input("Account Holder Full Name").strip()
        input_email = st.text_input("Corporate Email Address").strip().lower()
        submit_user = st.form_submit_button("Register Account Link")
        
        if submit_user and input_name and input_email:
            conn = sqlite3.connect(DB_FILE_PATH)
            cursor = conn.cursor()
            
            cursor.execute("SELECT 1 FROM travel_users WHERE email = ?", (input_email,))
            if cursor.fetchone():
                st.error(f"❌ Aborted: The email '{input_email}' already exists in system records.")
            else:
                cursor.execute("INSERT INTO travel_users (name, email) VALUES (?, ?)", (input_name, input_email))
                conn.commit()
                st.success(f"✅ Registered: {input_name}")
                st.rerun()
            conn.close()

    st.divider()

    # Form B: Process Custom Transactions (Enforces Duplication Filters)
    st.subheader("✈️ Dispatch New Transaction")
    conn = sqlite3.connect(DB_FILE_PATH)
    users_df = pd.read_sql_query("SELECT user_id, name FROM travel_users ORDER BY user_id DESC", conn)
    conn.close()
    
    if not users_df.empty:
        user_catalog = {row['name']: row['user_id'] for _, row in users_df.iterrows()}
        
        with st.form("booking_entry_form"):
            selected_client = st.selectbox("Select Active Client Account", options=list(user_catalog.keys()))
            dest_option = st.text_input("Booking Origin Country (e.g., Australia, India)", value="India").strip()
            channel_option = st.selectbox("Sales Channel", ["Internet", "Mobile Application"])
            tier_option = st.selectbox("Trip Type", ["RoundTrip", "OneWay", "CircleTrip"])
            stay_days = st.slider("Length of Stay (Days)", 0, 60, 5)
            flight_len = st.number_input("Flight Duration (Hours)", min_value=1.0, max_value=20.0, value=6.5, step=0.5)
            
            submit_booking = st.form_submit_button("Authorize & Post Transaction")

            if submit_booking and dest_option:
                calc_base = round((flight_len * 120.0) + 150.0, 2)
                calc_tax = round(calc_base * 0.18, 2)
                calc_total = calc_base + calc_tax
                date_str = pd.Timestamp.now().strftime("%Y-%m-%d")
                
                conn = sqlite3.connect(DB_FILE_PATH)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT 1 FROM booking 
                    WHERE user_id = ? AND destination = ? AND total_billing = ? AND booking_date = ?
                """, (user_catalog[selected_client], dest_option, calc_total, date_str))
                
                if cursor.fetchone():
                    st.warning("⚠️ Warning: An identical transaction log entry was caught by your security matrix.")
                else:
                    cursor.execute("""
                        INSERT INTO booking (user_id, destination, sales_channel, trip_type, length_of_stay, flight_duration, base_amount, tax_and_fees, total_billing, booking_date, purchase_lead, flight_hour, flight_day, wants_preferred_seat) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 12, 'Tuesday', 0)
                    """, (user_catalog[selected_client], dest_option, channel_option, tier_option, stay_days, flight_len, calc_base, calc_tax, calc_total, date_str))
                    conn.commit()
                    st.balloons()
                    st.success("Transaction successfully posted!")
                    st.rerun()
                conn.close()
    else:
        st.info("Input a user profile record above to initiate manual configurations.")

# ==========================================
# 4. REAL-TIME MONITORING PANELS
# ==========================================
with layout_col2:
    st.header("📊 Real-time Monitoring Panels")
    
    conn = sqlite3.connect(DB_FILE_PATH)
    query = """
        SELECT 
            b.booking_id AS [Booking ID], u.name AS [Client Name], u.email AS [Corporate Email], 
            b.destination AS [Booking Origin Country], b.sales_channel AS [Sales Channel], b.trip_type AS [Trip Type], 
            b.length_of_stay AS [Length of Stay (Days)], b.flight_duration AS [Flight Duration (Hours)], 
            b.base_amount AS [Base Amount ($)], b.tax_and_fees AS [Tax & Fees ($)], b.total_billing AS [Total Billing ($)], 
            b.booking_date AS [Booking Date]
        FROM booking b JOIN travel_users u ON b.user_id = u.user_id
        ORDER BY b.booking_id DESC
    """
    bookings_df = pd.read_sql_query(query, conn)
    conn.close()
    
    if not bookings_df.empty:
        # High-Level Metrics Summary Deck
        m1, m2, m3 = st.columns(3)
        m1.metric("Gross Analyzed Revenue", f"${bookings_df['Total Billing ($)'].sum():,.2f}")
        m2.metric("Active Regions Tracked", f"{bookings_df['Booking Origin Country'].nunique()} Regions")
        m3.metric("System Logs Processed", f"{len(bookings_df):,} Rows")
        
        st.divider()
        
        view_tab1, view_tab2 = st.tabs(["📋 Centralized Auditing Ledger", "📈 Analytical Projections"])
        
        with view_tab1:
            st.dataframe(bookings_df, use_container_width=True, height=350)
            
            csv_export = bookings_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export Aligned 15-Column Portfolio Sheet (.CSV)",
                data=csv_export,
                file_name="TrovenLabs_Production_Ledger.csv",
                mime="text/csv",
                type="primary",
                use_container_width=True
            )
            
        with view_tab2:
            timeline_df = bookings_df.copy().sort_values(by="Booking Date")
            timeline_df['Cumulative Total Revenue ($)'] = timeline_df['Total Billing ($)'].cumsum()
            
            st.write("**📈 Cumulative Corporate Growth Trajectory**")
            st.line_chart(data=timeline_df, x="Booking Date", y="Cumulative Total Revenue ($)", color="#29b5e8")
            
            st.write("**📊 Top Booking Origins Generation Demands**")
            st.bar_chart(bookings_df['Booking Origin Country'].value_counts().head(10))