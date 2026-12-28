
import os
import mysql.connector
from datetime import datetime


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "number_plate_db")
    )


def save_vehicle_record(vehicle_number, confidence):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO vehicle_records
        (vehicle_number, confidence, detection_date, detection_time)
        VALUES (%s, %s, %s, %s)
        """

        now = datetime.now()

        values = (
            vehicle_number.upper().strip(),
            float(confidence),
            now.date(),
            now.time().replace(microsecond=0)
        )

        cursor.execute(query, values)
        conn.commit()

        return True

    except mysql.connector.Error:
        if conn and conn.is_connected():
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def fetch_vehicle_records():
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, vehicle_number, confidence,
                   detection_date, detection_time
            FROM vehicle_records
            ORDER BY detection_date DESC,
                     detection_time DESC, id DESC
        """)

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
