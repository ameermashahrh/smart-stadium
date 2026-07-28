import sqlite3

DB_PATH = "data/stadium.db"

def check_ticket(seat_number):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tickets WHERE seat_number=?", (seat_number,))
    ticket = cursor.fetchone()

    if ticket is None:
        print("❌ Invalid Ticket")
    elif ticket[5] == 1:
        print("❌ Ticket Already Used")
    else:
        print("✅ Access Granted")

        cursor.execute("UPDATE tickets SET used=1 WHERE seat_number=?", (seat_number,))
        conn.commit()

    conn.close()

print("Scanner is running...")

seat = input("Enter Seat Number to Scan: ")
check_ticket(seat)