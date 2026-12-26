
import mysql.connector
from datetime import datetime

def save_vehicle_record(vehicle_number, confidence):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root123",
            database="number_plate_db"
        )

        cursor = conn.cursor()

        query = """
        INSERT INTO vehicle_records
        (vehicle_number, confidence, detection_date, detection_time)
        VALUES (%s, %s, %s, %s)
        """

        now = datetime.now()

        values = (
            vehicle_number,
            float(confidence),
            now.date(),
            now.time().replace(microsecond=0)
        )

        cursor.execute(query, values)
        conn.commit()

        print("Record saved successfully!")

        cursor.close()
        conn.close()

    except mysql.connector.Error as err:
        print("Database Error:", err)
