import uuid


from generators.users import generate_users
from generators.teams import generate_teams
from generators.projects import generate_projects
from generators.tasks import generate_tasks
from generators.subtasks import generate_subtasks
from generators.comments import generate_comments





from datetime import datetime

import os
import sqlite3
from dotenv import load_dotenv

def load_config():
    """Load environment variables from .env file"""
    load_dotenv()

    config = {
        "database_path": os.getenv(
            "DATABASE_PATH", "output/asana_simulation.sqlite"
        )
    }

    return config


def create_database(db_path: str):
    """Create SQLite database and apply schema.sql"""
    # Ensure output directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    # Connect to SQLite database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Load and execute schema.sql
    with open("schema.sql", "r", encoding="utf-8") as schema_file:
        schema_sql = schema_file.read()
        cursor.executescript(schema_sql)

    conn.commit()
    conn.close()


def main():
    print("🔧 Loading configuration...")
    config = load_config()

    print("🗄️  Creating database...")
    create_database(config["database_path"])

    # Connect to database
    conn = sqlite3.connect(config["database_path"])

    # Create organization
    organization_id = str(uuid.uuid4())
    conn.execute(
        """
        INSERT INTO organizations (organization_id, name, created_at)
        VALUES (?, ?, ?)
        """,
        (organization_id, "Acme SaaS", datetime.now())
    )
    conn.commit()

    print("🏢 Organization created.")

    # Generate users
    generate_users(
        conn=conn,
        organization_id=organization_id,
        num_users=int(os.getenv("NUM_USERS", 7200))
    )
    
    # Generate teams
    generate_teams(
        conn=conn,
        organization_id=organization_id,
        num_teams=int(os.getenv("NUM_TEAMS", 200))
    )
    # Generate projects
    generate_projects(
        conn=conn,
        organization_id=organization_id,
        num_projects=int(os.getenv("NUM_PROJECTS", 1800))
    )
    # Generate tasks
    generate_tasks(conn)
    
    # Generate subtasks
    generate_subtasks(conn)
    
    # Generate comments
    generate_comments(conn)




    conn.close()

    print("✅ User generation complete.")



if __name__ == "__main__":
    main()
