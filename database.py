import sqlite3

def init_db():
    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS tickets 
                      (id TEXT PRIMARY KEY, seat_class TEXT)''')
    
    cursor.execute("SELECT COUNT(*) FROM tickets")
    if cursor.fetchone()[0] == 0:
        dummy_data = [
            ('T-V-001', 'V'),
            ('T-A-002', 'A'),
            ('T-B-003', 'B'),
            ('T-C-004', 'C'),
            ('T-D-005', 'D'),
            ('101-THREAT', 'A') 
        ]
        cursor.executemany("INSERT INTO tickets VALUES (?, ?)", dummy_data)
        conn.commit()
    conn.close()

def get_ticket_info(ticket_id):
    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()
    cursor.execute("SELECT seat_class FROM tickets WHERE id = ?", (ticket_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {'Seat_Class': row[0]}
    return None