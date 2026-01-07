import uuid
import random
from datetime import datetime, timedelta


# -----------------------------
# Subtask configuration
# -----------------------------

SUBTASK_PROBABILITY = 0.35
SUBTASK_COUNT_RANGE = (2, 5)

SUBTASK_TEMPLATES = [
    "Add unit tests",
    "Update documentation",
    "Fix edge cases",
    "Address review feedback",
    "Verify behavior in staging",
    "Coordinate with team",
    "Perform QA checks",
    "Resolve remaining issues"
]


# -----------------------------
# Core generator
# -----------------------------

def generate_subtasks(conn):
    """
    Generate subtasks for a subset of tasks.
    """
    cursor = conn.cursor()

    # Fetch parent tasks
    cursor.execute(
        """
        SELECT task_id, assignee_id, created_at, completed, completed_at
        FROM tasks
        """
    )
    tasks = cursor.fetchall()

    subtasks = []

    for task_id, task_assignee, created_at, completed, completed_at in tasks:
        if random.random() > SUBTASK_PROBABILITY:
            continue

        num_subtasks = random.randint(*SUBTASK_COUNT_RANGE)

        # Convert created_at once
        parent_created_at = datetime.fromisoformat(created_at)

        parent_completed_at = None
        if completed and completed_at:
            parent_completed_at = datetime.fromisoformat(completed_at)

        for _ in range(num_subtasks):
            subtask_id = str(uuid.uuid4())

            # Subtask assignment:
            # usually same as parent, sometimes unassigned
            assignee_id = (
                task_assignee
                if task_assignee and random.random() < 0.8
                else None
            )

            subtask_completed = completed
            subtask_completed_at = None

            if subtask_completed and parent_completed_at:
                offset_days = random.randint(0, 3)
                subtask_completed_at = parent_completed_at - timedelta(days=offset_days)

            subtasks.append(
                (
                    subtask_id,
                    task_id,              # parent_task_id
                    assignee_id,
                    random.choice(SUBTASK_TEMPLATES),
                    parent_created_at,
                    subtask_completed,
                    subtask_completed_at
                )
            )

    cursor.executemany(
        """
        INSERT INTO subtasks (
            subtask_id,
            parent_task_id,
            assignee_id,
            name,
            created_at,
            completed,
            completed_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        subtasks
    )

    conn.commit()

    print(f"🧩 Generated {len(subtasks)} subtasks.")
