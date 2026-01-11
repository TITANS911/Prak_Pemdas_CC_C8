import sqlite3
from datetime import datetime
import json

DB_NAME = "sistedis.db"

def init_db():
    """Initialize database dengan semua tabel yang diperlukan"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            gas_ppm REAL,
            gas_status TEXT,
            rgb_r INTEGER,
            rgb_g INTEGER,
            rgb_b INTEGER
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS detection_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            detected_class TEXT,
            confidence REAL,
            rgb_delta_r INTEGER,
            rgb_delta_g INTEGER,
            rgb_delta_b INTEGER
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS servo_commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            command_type TEXT,
            target_position TEXT,
            mode TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS calibration_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            bg_r INTEGER,
            bg_g INTEGER,
            bg_b INTEGER
        )
    """)

    conn.commit()
    conn.close()
    print("✓ Database initialized")


def insert_sensor_data(gas_ppm, gas_status, rgb_r, rgb_g, rgb_b):
    """Log sensor reading"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO sensor_data (gas_ppm, gas_status, rgb_r, rgb_g, rgb_b) 
        VALUES (?, ?, ?, ?, ?)
    """, (gas_ppm, gas_status, rgb_r, rgb_g, rgb_b))
    conn.commit()
    conn.close()


def insert_detection_data(detected_class, confidence, rgb_delta_r, rgb_delta_g, rgb_delta_b):
    """Log detection result"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO detection_data (detected_class, confidence, rgb_delta_r, rgb_delta_g, rgb_delta_b) 
        VALUES (?, ?, ?, ?, ?)
    """, (detected_class, confidence, rgb_delta_r, rgb_delta_g, rgb_delta_b))
    conn.commit()
    conn.close()


def insert_servo_command(command_type, target_position, mode):
    """Log servo command"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO servo_commands (command_type, target_position, mode) 
        VALUES (?, ?, ?)
    """, (command_type, target_position, mode))
    conn.commit()
    conn.close()


def insert_calibration(bg_r, bg_g, bg_b):
    """Log calibration event"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO calibration_history (bg_r, bg_g, bg_b) 
        VALUES (?, ?, ?)
    """, (bg_r, bg_g, bg_b))
    conn.commit()
    conn.close()


def get_latest_sensor_data():
    """Get latest sensor reading"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT timestamp, gas_ppm, gas_status, rgb_r, rgb_g, rgb_b 
        FROM sensor_data ORDER BY id DESC LIMIT 1
    """)
    row = c.fetchone()
    conn.close()

    if row:
        return {
            "timestamp": row[0],
            "gas_ppm": row[1],
            "gas_status": row[2],
            "rgb": {"r": row[3], "g": row[4], "b": row[5]}
        }
    return None


def get_detection_stats(hours=24):
    """Get detection statistics untuk periode tertentu"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(f"""
        SELECT detected_class, COUNT(*) as count, AVG(confidence) as avg_confidence
        FROM detection_data
        WHERE timestamp > datetime('now', '-{hours} hours')
        GROUP BY detected_class
    """)
    rows = c.fetchall()
    conn.close()

    stats = {}
    for row in rows:
        stats[row[0]] = {
            "count": row[1],
            "avg_confidence": round(row[2], 2)
        }
    return stats


def get_sensor_history(limit=100):
    """Get recent sensor readings"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT timestamp, gas_ppm, gas_status, rgb_r, rgb_g, rgb_b
        FROM sensor_data
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "timestamp": row[0],
            "gas_ppm": row[1],
            "gas_status": row[2],
            "rgb": {"r": row[3], "g": row[4], "b": row[5]}
        })
    return result


def get_servo_history(limit=50):
    """Get servo command history"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT timestamp, command_type, target_position, mode
        FROM servo_commands
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "timestamp": row[0],
            "command_type": row[1],
            "target_position": row[2],
            "mode": row[3]
        })
    return result



def insert_detection_data(label, confidence):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO detection_data (label, confidence) VALUES (?, ?)", (label, confidence))
    conn.commit()
    conn.close()


def get_latest_detection_data():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT timestamp, label, confidence FROM detection_data ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()

    if row:
        return {"timestamp": row[0], "label": row[1], "confidence": row[2]}
    return None