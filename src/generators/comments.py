import uuid
import random
from datetime import datetime, timedelta


# -----------------------------
# Comment configuration
# -----------------------------

COMMENT_PROBABILITY = 0.45          # ~45% of tasks have comments
COMMENTS_PER_TASK_RANGE = (1, 4)

COMMENT_TEMPLATES = {
    "progress": [
        "Making progress on this.",
        "Work is underway.",
        "Started working on this.",
        "Will share an update soon.",
        "This is in progress."
    ],
    "blocked": [
        "Blocked on input from another team.",
        "Waiting on dependency.",
        "Currently blocked.",
        "Need clarification before proceeding."
    ],
    "review": [
        "Ready for review.",
        "Please take a look when you get a chance.",
        "Added for review.",
        "Feedback would be appreciated."
    ],
    "done": [
        "Completed and ready to close.",
        "This is now done.",
        "Closing this out.",
        "Merged and verified."
    ]
}


# -----------------------------
# Core generator
# -----------------------------

def generate_comments(conn):
    """
    Generate comments for a subset of tasks.
    """
    cursor = conn.cursor()

    # Fetch tasks
    cursor.execute(
        """
        SELECT task_id, assignee_id, created_at, completed, completed_at
        FROM tasks
        """
    )
    tasks = cursor.fetchall()

    # Fetch active users
    cursor.execute(
        "SELECT user_id FROM users WHERE active = 1"
    )
    active_users = [row[0] for row in cursor.fetchall()]

    comments = []

    for task_id, assignee_id, created_at, completed, completed_at in tasks:
        if random.random() > COMMENT_PROBABILITY:
            continue

        num_comments = random.randint(*COMMENTS_PER_TASK_RANGE)

        task_created_at = datetime.fromisoformat(created_at)
        task_completed_at = (
            datetime.fromisoformat(completed_at)
            if completed and completed_at
            else None
        )

        for i in range(num_comments):
            comment_id = str(uuid.uuid4())

            # Author selection:
            # usually assignee, sometimes someone else
            if assignee_id and random.random() < 0.7:
                author_id = assignee_id
            else:
                author_id = random.choice(active_users)

            # Decide comment type
            if completed and i == num_comments - 1:
                category = "done"
            else:
                category = random.choices(
                    population=["progress", "blocked", "review"],
                    weights=[0.6, 0.15, 0.25]
                )[0]

            content = random.choice(COMMENT_TEMPLATES[category])

            # Timestamp logic
            if task_completed_at:
                comment_time = task_created_at + timedelta(
                    seconds=random.randint(
                        0,
                        int((task_completed_at - task_created_at).total_seconds())
                    )
                )
            else:
                comment_time = task_created_at + timedelta(
                    days=random.randint(0, 14)
                )

            comments.append(
                (
                    comment_id,
                    task_id,
                    author_id,
                    content,
                    comment_time
                )
            )

    cursor.executemany(
        """
        INSERT INTO comments (
        comment_id,
        task_id,
        author_id,
        body,
        created_at
    )

        VALUES (?, ?, ?, ?, ?)
        """,
        comments
    )

    conn.commit()

    print(f"💬 Generated {len(comments)} comments.")
