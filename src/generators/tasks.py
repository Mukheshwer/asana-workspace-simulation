import uuid
import random
from datetime import datetime, timedelta


# -----------------------------
# Task configuration
# -----------------------------

UNASSIGNED_PROBABILITY = 0.15
OVERDUE_PROBABILITY = 0.05

TASKS_PER_PROJECT_RANGE = (30, 180)

TASK_NAME_TEMPLATES = [
    # Investigation / debugging
    "Investigate {area} failure",
    "Investigate {area} performance issue",
    "Investigate unexpected behavior in {area}",
    "Analyze logs related to {area}",
    "Root cause analysis for {area} issue",

    # Bug fixes
    "Fix {area} bug",
    "Fix edge case in {area}",
    "Fix regression affecting {area}",
    "Resolve {area} related errors",
    "Patch issue in {area}",

    # Feature work
    "Implement {feature}",
    "Implement support for {feature}",
    "Add {feature} functionality",
    "Extend {area} to support {feature}",
    "Enable {feature} in {area}",

    # Refactoring / cleanup
    "Refactor {area} module",
    "Refactor legacy code in {area}",
    "Clean up {area} implementation",
    "Improve code structure in {area}",

    # Testing / QA
    "Add unit tests for {area}",
    "Add integration tests for {feature}",
    "Improve test coverage for {area}",
    "Fix failing tests in {area}",

    # Review / polish
    "Review {feature} changes",
    "Review recent updates to {area}",
    "Address review feedback for {feature}",
    "Finalize implementation of {feature}",

    # Documentation / follow-ups
    "Update documentation for {area}",
    "Document usage of {feature}",
    "Add internal notes for {area}",
    "Prepare rollout notes for {feature}"
]


AREAS = [
    "Auth",
    "Billing",
    "Dashboard",
    "API",
    "Search",
    "Notifications",
    "Permissions",
    "User Management",
    "Reporting",
    "Data Pipeline",
    "Webhooks",
    "Integrations",
    "Caching Layer",
    "Rate Limiting",
    "Background Jobs"
]
FEATURES = [
    "Onboarding",
    "Payments",
    "Analytics",
    "Reporting",
    "Exports",
    "Role-Based Access",
    "Audit Logs",
    "Real-Time Sync",
    "Performance Monitoring",
    "Usage Insights",
    "Data Import",
    "Third-Party Integration"
]


# -----------------------------
# Helper functions
# -----------------------------

def generate_task_name():
    template = random.choice(TASK_NAME_TEMPLATES)
    return template.format(
        area=random.choice(AREAS),
        feature=random.choice(FEATURES)
    )


def generate_due_date(created_at: datetime):
    """
    Generate a realistic due date distribution.
    """
    bucket = random.choices(
        population=["short", "medium", "long", "none"],
        weights=[0.25, 0.40, 0.25, 0.10]
    )[0]

    if bucket == "none":
        return None

    if bucket == "short":
        return created_at + timedelta(days=random.randint(3, 7))

    if bucket == "medium":
        return created_at + timedelta(days=random.randint(10, 30))

    return created_at + timedelta(days=random.randint(31, 90))


# -----------------------------
# Core generator
# -----------------------------

def generate_tasks(conn):
    """
    Generate tasks for all projects.
    """
    cursor = conn.cursor()

    # Fetch required data
    cursor.execute("SELECT project_id FROM projects")
    project_ids = [row[0] for row in cursor.fetchall()]

    cursor.execute(
        "SELECT section_id, project_id FROM sections"
    )
    sections_by_project = {}
    for section_id, project_id in cursor.fetchall():
        sections_by_project.setdefault(project_id, []).append(section_id)

    cursor.execute(
        "SELECT user_id FROM users WHERE active = 1"
    )
    active_users = [row[0] for row in cursor.fetchall()]

    if not project_ids or not active_users:
        raise RuntimeError("Missing projects or users for task generation.")

    tasks = []

    now = datetime.now()

    for project_id in project_ids:
        sections = sections_by_project.get(project_id, [])
        if not sections:
            continue

        num_tasks = random.randint(*TASKS_PER_PROJECT_RANGE)

        for _ in range(num_tasks):
            task_id = str(uuid.uuid4())
            section_id = random.choice(sections)

            created_at = now - timedelta(
                days=random.randint(0, 180)
            )

            # Assignment
            assignee_id = None
            if random.random() > UNASSIGNED_PROBABILITY:
                assignee_id = random.choice(active_users)

            due_date = generate_due_date(created_at)

            # Completion logic
            completed = random.choices(
                [0, 1],
                weights=[0.35, 0.65]
            )[0]

            completed_at = None
            if completed:
                completed_at = created_at + timedelta(
                    days=random.randint(1, 30)
                )

                # Overdue correction
                if due_date and completed_at > due_date:
                    completed_at = due_date - timedelta(days=1)

            # Force overdue tasks
            if due_date and not completed and random.random() < OVERDUE_PROBABILITY:
                pass  # intentionally overdue

            tasks.append(
                (
                    task_id,
                    project_id,
                    section_id,
                    assignee_id,
                    generate_task_name(),
                    None,
                    due_date,
                    created_at,
                    completed,
                    completed_at
                )
            )

    cursor.executemany(
        """
        INSERT INTO tasks (
            task_id,
            project_id,
            section_id,
            assignee_id,
            name,
            description,
            due_date,
            created_at,
            completed,
            completed_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        tasks
    )

    conn.commit()

    print(f"📝 Generated {len(tasks)} tasks.")
