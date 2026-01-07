import uuid
import random
from datetime import datetime, timedelta


# -----------------------------
# Project configuration
# -----------------------------

PROJECT_TYPES = [
    "engineering_sprint",
    "cross_functional",
    "marketing_campaign",
    "operations",
    "evergreen"
]

PROJECT_TYPE_WEIGHTS = [0.35, 0.25, 0.15, 0.15, 0.10]

PROJECT_NAME_TEMPLATES = {
    "engineering_sprint": [
        "Sprint {number}",
        "Q{quarter} Engineering Sprint",
        "Platform Stability Sprint"
    ],
    "cross_functional": [
        "{feature} Launch",
        "{feature} Rollout Initiative",
        "{feature} Phase {number}"
    ],
    "marketing_campaign": [
        "{quarter} Campaign",
        "{product} Launch Campaign",
        "Growth Experiment {number}"
    ],
    "operations": [
        "Internal Process Improvements",
        "Operational Readiness",
        "Compliance Tracking"
    ],
    "evergreen": [
        "Team Backlog",
        "Incoming Requests",
        "Long-Term Improvements"
    ]
}

FEATURES = ["Onboarding", "Payments", "Search", "Notifications", "Analytics"]
PRODUCTS = ["Core Platform", "Mobile App", "Admin Console"]


SECTION_TEMPLATES = {
    "engineering_sprint": ["Backlog", "In Progress", "Code Review", "Done"],
    "cross_functional": ["Planning", "Execution", "Validation", "Done"],
    "marketing_campaign": ["Ideation", "Content", "Launch", "Results"],
    "operations": ["To Do", "In Progress", "Done"],
    "evergreen": ["Backlog", "In Progress", "Done"]
}


# -----------------------------
# Helper functions
# -----------------------------

def generate_project_name(project_type: str):
    template = random.choice(PROJECT_NAME_TEMPLATES[project_type])

    return template.format(
        number=random.randint(1, 10),
        quarter=random.randint(1, 4),
        feature=random.choice(FEATURES),
        product=random.choice(PRODUCTS)
    )


# -----------------------------
# Core generator
# -----------------------------

def generate_projects(conn, organization_id: str, num_projects: int):
    """
    Generate projects and sections.

    Args:
        conn: SQLite connection
        organization_id: ID of the organization
        num_projects: Number of projects to generate
    """
    cursor = conn.cursor()

    # Fetch all teams
    cursor.execute(
        "SELECT team_id FROM teams"
    )
    team_ids = [row[0] for row in cursor.fetchall()]

    if not team_ids:
        raise RuntimeError("No teams found. Cannot create projects.")

    projects = []
    sections = []

    now = datetime.now()

    for _ in range(num_projects):
        project_id = str(uuid.uuid4())
        owning_team_id = random.choice(team_ids)

        project_type = random.choices(
            PROJECT_TYPES,
            weights=PROJECT_TYPE_WEIGHTS
        )[0]

        name = generate_project_name(project_type)

        created_at = now - timedelta(
            days=random.randint(0, 180)
        )

        # Archive logic
        archived = random.choices(
            [0, 1],
            weights=[0.8, 0.2]
        )[0]

        archived_at = None
        if archived:
            archived_at = created_at + timedelta(
                days=random.randint(14, 120)
            )

        projects.append(
            (
                project_id,
                organization_id,
                owning_team_id,
                name,
                None,
                created_at,
                archived,
                archived_at
            )
        )

        # Create sections
        for position, section_name in enumerate(
            SECTION_TEMPLATES[project_type]
        ):
            section_id = str(uuid.uuid4())

            sections.append(
                (
                    section_id,
                    project_id,
                    section_name,
                    position
                )
            )

    # Insert projects
    cursor.executemany(
        """
        INSERT INTO projects (
            project_id,
            organization_id,
            owning_team_id,
            name,
            description,
            created_at,
            archived,
            archived_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        projects
    )

    # Insert sections
    cursor.executemany(
        """
        INSERT INTO sections (
            section_id,
            project_id,
            name,
            position
        )
        VALUES (?, ?, ?, ?)
        """,
        sections
    )

    conn.commit()

    print(f"📁 Generated {len(projects)} projects.")
    print(f"📂 Generated {len(sections)} sections.")
