import sqlite3
import qrcode
import os

DB_PATH = "data/stadium.db"

def create_ticket(name, seat_number, section):
    os.makedirs("tickets", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # بيانات التذكرة
    ticket_data = f"{name}|{seat_number}|{section}"

    # إنشاء QR
    qr = qrcode.make(ticket_data)
    qr_path = f"tickets/{seat_number}.png"
    qr.save(qr_path)

    # حفظ في قاعدة البيانات
    cursor.execute("""
    INSERT INTO tickets (name, seat_number, section, qr_code)
    VALUES (?, ?, ?, ?)
    """, (name, seat_number, section, qr_path))

    conn.commit()
    conn.close()

    print("Ticket Created Successfully ✅")
    print("QR saved at:", qr_path)

if __name__ == "__main__":
    name = input("Enter Name: ")
    seat = input("Enter Seat Number: ")
    section = input("Enter Section: ")

    create_ticket(name, seat, section)