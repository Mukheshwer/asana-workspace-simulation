import uuid
import random
from datetime import datetime


# -----------------------------
# Team configuration
# -----------------------------

DEPARTMENTS = ["Engineering", "Product", "Marketing", "Operations"]

TEAM_NAMES = {
    "Engineering": [
        "Backend Platform",
        "Frontend Experience",
        "Infrastructure",
        "Core Services",
        "Developer Productivity"
    ],
    "Product": [
        "Product Strategy",
        "User Experience",
        "Platform Product"
    ],
    "Marketing": [
        "Growth Marketing",
        "Content & SEO",
        "Brand Marketing"
    ],
    "Operations": [
        "Business Operations",
        "Internal Tools",
        "Compliance & Risk"
    ]
}


# -----------------------------
# Core generator
# -----------------------------

def generate_teams(conn, organization_id: str, num_teams: int):
    """
    Generate teams and team memberships.

    Args:
        conn: SQLite connection
        organization_id: ID of the organization
        num_teams: Number of teams to generate
    """
    cursor = conn.cursor()

    # Fetch all active users
    cursor.execute(
        "SELECT user_id FROM users WHERE active = 1"
    )
    user_ids = [row[0] for row in cursor.fetchall()]

    if not user_ids:
        raise RuntimeError("No active users found. Cannot create teams.")

    teams = []
    memberships = []

    for _ in range(num_teams):
        team_id = str(uuid.uuid4())
        department = random.choice(DEPARTMENTS)
        team_name = random.choice(TEAM_NAMES[department])

        created_at = datetime.now()

        teams.append(
            (
                team_id,
                organization_id,
                team_name,
                department,
                created_at
            )
        )

        # Decide team size (realistic distribution)
        team_size = random.choices(
            population=[8, 12, 20, 35, 60],
            weights=[0.3, 0.3, 0.2, 0.15, 0.05]
        )[0]

        team_members = random.sample(
            user_ids,
            k=min(team_size, len(user_ids))
        )

        # Assign one leader per team
        leader_id = random.choice(team_members)

        for user_id in team_members:
            role = "lead" if user_id == leader_id else "member"

            memberships.append(
                (
                    team_id,
                    user_id,
                    role,
                    created_at
                )
            )

    # Insert teams
    cursor.executemany(
        """
        INSERT INTO teams (
            team_id,
            organization_id,
            name,
            department,
            created_at
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        teams
    )

    # Insert memberships
    cursor.executemany(
        """
        INSERT INTO team_memberships (
            team_id,
            user_id,
            role,
            joined_at
        )
        VALUES (?, ?, ?, ?)
        """,
        memberships
    )

    conn.commit()

    print(f"👥 Generated {len(teams)} teams.")
    print(f"🔗 Generated {len(memberships)} team memberships.")
