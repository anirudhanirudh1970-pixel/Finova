
from database import get_connection

def seed_sbi():
    conn = get_connection()
    cursor = conn.cursor()

    # Add SBI only if it does not already exist
    if cursor.__class__.__module__.startswith("psycopg2"):
        cursor.execute(
            "SELECT id FROM banks WHERE bank_name = %s",
            ("State Bank of India",)
        )
    else:
        cursor.execute(
            "SELECT id FROM banks WHERE bank_name = ?",
            ("State Bank of India",)
        )

    result = cursor.fetchone()

    if result:
        bank_id = result["id"]
    else:
        if cursor.__class__.__module__.startswith("psycopg2"):
            cursor.execute(
                "INSERT INTO banks (bank_name, dicgc_status) "
                "VALUES (%s, %s) RETURNING id",
                ("State Bank of India", "unverified")
            )
            bank_id = cursor.fetchone()["id"]
        else:
            cursor.execute(
                "INSERT INTO banks (bank_name, dicgc_status) "
                "VALUES (?, ?)",
                ("State Bank of India", "unverified")
            )
            bank_id = cursor.lastrowid

    conn.commit()
    conn.close()
    print("SBI bank record added successfully!")

if __name__ == "__main__":
    seed_sbi()
