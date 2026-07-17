from datetime import datetime

from database import get_connection


def seed_sample_data():
    conn = get_connection()
    cursor = conn.cursor()

    if cursor.execute("SELECT COUNT(*) FROM lands").fetchone()[0] == 0:
        lands = [
            ("Green Valley Plot", "Central", 2500, 1800000, 2400000, "Available", "Prime residential parcel"),
            ("Hill Crest Acres", "North", 4000, 2200000, 2850000, "Sold", "Scenic urban land"),
            ("Riverfront Estate", "West", 3200, 1950000, 2500000, "Available", "High demand area"),
            ("Metro Junction", "East", 5000, 2600000, 3400000, "Available", "Commercial corridor"),
            ("Garden Lane", "South", 2800, 1500000, 2050000, "Sold", "Family housing zone"),
        ]
        cursor.executemany(
            """
            INSERT INTO lands (land_name, district, area_sqft, purchase_price, current_market_price, status, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            lands,
        )

    if cursor.execute("SELECT COUNT(*) FROM buyers").fetchone()[0] == 0:
        buyers = [
            ("Ava Sharma", "9876543210", "ava@example.com", "Rajiv Nagar"),
            ("Noah Patel", "9123456780", "noah@example.com", "Gandhinagar"),
            ("Mia Khan", "9988776655", "mia@example.com", "Banjara Hills"),
            ("Liam Rao", "8877665544", "liam@example.com", "Kondapur"),
        ]
        cursor.executemany(
            "INSERT INTO buyers (full_name, phone, email, address) VALUES (?, ?, ?, ?)",
            buyers,
        )

    if cursor.execute("SELECT COUNT(*) FROM sellers").fetchone()[0] == 0:
        sellers = [
            ("Ravi Mehta", "9090909090", "ravi@example.com", "Miyapur"),
            ("Sonia Verma", "8080808080", "sonia@example.com", "Hitech City"),
            ("Karthik Iyer", "7070707070", "karthik@example.com", "Madhapur"),
            ("Pooja Nair", "6060606060", "pooja@example.com", "Jubilee Hills"),
        ]
        cursor.executemany(
            "INSERT INTO sellers (full_name, phone, email, address) VALUES (?, ?, ?, ?)",
            sellers,
        )

    if cursor.execute("SELECT COUNT(*) FROM registrations").fetchone()[0] == 0:
        reg_rows = [
            ("REG-1001", "2025-01-15", 1, 1, 1, 120000.0, 5000.0, 125000.0),
            ("REG-1002", "2025-02-10", 2, 2, 2, 142500.0, 6000.0, 148500.0),
            ("REG-1003", "2025-03-20", 3, 3, 3, 125000.0, 5500.0, 130500.0),
            ("REG-1004", "2025-04-25", 4, 4, 4, 170000.0, 7000.0, 177000.0),
        ]
        cursor.executemany(
            """
            INSERT INTO registrations (registration_number, registration_date, land_id, buyer_id, seller_id, stamp_duty, registration_fee, total_cost)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            reg_rows,
        )

    if cursor.execute("SELECT COUNT(*) FROM investments").fetchone()[0] == 0:
        investments = [
            (1, 1800000, 2400000, 600000, 33.33),
            (2, 2200000, 2850000, 650000, 29.55),
            (3, 1950000, 2500000, 550000, 28.21),
            (4, 2600000, 3400000, 800000, 30.77),
            (5, 1500000, 2050000, 550000, 36.67),
        ]
        cursor.executemany(
            "INSERT INTO investments (land_id, purchase_price, current_market_price, profit, roi_percent) VALUES (?, ?, ?, ?, ?)",
            investments,
        )

    conn.commit()
    conn.close()
