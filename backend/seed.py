
from database import get_connection, initialize_database

initialize_database()

conn = get_connection()
cursor = conn.cursor()

# DEMONSTRATION RECORDS ONLY.
# These are fictional banks and rates.

sample_banks = [
    (
        "Demo Bank A",
        "Bengaluru",
        "Demo Branch A",
        "0000000000",
        None,
        None,
        "unverified"
    ),
    (
        "Demo Bank B",
        "Bengaluru",
        "Demo Branch B",
        "0000000000",
        None,
        None,
        "unverified"
    )
]

for bank in sample_banks:

    cursor.execute("""
        INSERT INTO banks (
            bank_name,
            city,
            branch_address,
            contact_number,
            latitude,
            longitude,
            dicgc_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, bank)


sample_deposits = [
    (1, "FD", 7.0, 12, 1000, "general",
     "Check official terms", None, None),

    (1, "RD", 6.8, 12, 500, "general",
     "Check official terms", None, None),

    (2, "FD", 7.5, 12, 1000, "general",
     "Check official terms", None, None),

    (2, "RD", 7.2, 12, 500, "general",
     "Check official terms", None, None)
]

for deposit in sample_deposits:

    cursor.execute("""
        INSERT INTO deposits (
            bank_id,
            deposit_type,
            interest_rate,
            tenure_months,
            minimum_amount,
            customer_category,
            premature_withdrawal,
            source_url,
            verified_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, deposit)

conn.commit()
conn.close()

print("ArthaAI database initialized successfully!")
