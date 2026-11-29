
import sqlite3

DATABASE = "arthaai.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS banks (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            bank_name TEXT NOT NULL,

            city TEXT,

            branch_address TEXT,

            contact_number TEXT,

            latitude REAL,

            longitude REAL,

            dicgc_status TEXT DEFAULT 'unverified'

        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deposits (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            bank_id INTEGER,

            deposit_type TEXT NOT NULL,

            interest_rate REAL NOT NULL,

            tenure_months INTEGER NOT NULL,

            minimum_amount REAL,

            customer_category TEXT,

            premature_withdrawal TEXT,

            source_url TEXT,

            verified_date TEXT,

            FOREIGN KEY(bank_id) REFERENCES banks(id)

        )
    """)

    conn.commit()
    conn.close()


def get_all_banks():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM banks")

    banks = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return banks


def get_all_deposits():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            banks.bank_name,
            banks.city,
            banks.dicgc_status,
            deposits.deposit_type,
            deposits.interest_rate,
            deposits.tenure_months,
            deposits.minimum_amount,
            deposits.source_url,
            deposits.verified_date

        FROM deposits

        JOIN banks ON banks.id = deposits.bank_id
    """)

    deposits = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return deposits
