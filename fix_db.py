import sqlite3
try:
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("ALTER TABLE user ADD COLUMN profile_pic VARCHAR(120) DEFAULT 'default.jpg'")
    conn.commit()
    print("SUCCESS: profile_pic column added.")
except Exception as e:
    print(f"ERROR: {e}")
finally:
    conn.close()
