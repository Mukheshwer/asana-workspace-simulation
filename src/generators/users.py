import uuid
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

# -----------------------------
# Configuration pools
# -----------------------------

JOB_FUNCTIONS = [
    "Engineering",
    "Product",
    "Marketing",
    "Operations"
]

EMAIL_DOMAIN = "company.com"


# -----------------------------
# Core generator
# -----------------------------

def generate_users(conn, organization_id: str, num_users: int):
    """
    Generate users and insert them into the database.

    Args:
        conn: SQLite connection
        organization_id: ID of the organization
        num_users: Number of users to generate
    """
    cursor = conn.cursor()

    users = []

    for _ in range(num_users):
        user_id = str(uuid.uuid4())
        full_name = fake.name()
        email = (
            full_name.lower()
            .replace(" ", ".")
            .replace("'", "")
            + "."
            + user_id[:8]
            + "@"
            + EMAIL_DOMAIN
        )


        job_function = random.choice(JOB_FUNCTIONS)

        created_at = fake.date_time_between(
            start_date="-6M",
            end_date="now"
        )

        active = random.choices(
            [1, 0],
            weights=[0.95, 0.05]
        )[0]

        users.append(
            (
                user_id,
                organization_id,
                full_name,
                email,
                job_function,
                created_at,
                active
            )
        )

    cursor.executemany(
        """
        INSERT INTO users (
            user_id,
            organization_id,
            full_name,
            email,
            job_function,
            created_at,
            active
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        users
    )

    conn.commit()

    print(f"👤 Generated {len(users)} users.")
