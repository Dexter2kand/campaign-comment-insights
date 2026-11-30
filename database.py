
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "campaign_insights.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    conn = get_connection()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            product_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            active_ingredient TEXT
        );

        CREATE TABLE IF NOT EXISTS campaigns (
            campaign_id TEXT PRIMARY KEY,
            product_id TEXT NOT NULL,
            name TEXT,
            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        );

        CREATE TABLE IF NOT EXISTS posts (
            post_id TEXT PRIMARY KEY,
            campaign_id TEXT NOT NULL,
            FOREIGN KEY (campaign_id)
                REFERENCES campaigns(campaign_id)
        );

        CREATE TABLE IF NOT EXISTS comments (
            comment_id TEXT PRIMARY KEY,
            post_id TEXT,
            text TEXT NOT NULL,
            edited_at TEXT,
            content_hash TEXT,
            FOREIGN KEY (post_id)
                REFERENCES posts(post_id)
        );
        CREATE TABLE IF NOT EXISTS classifications (
    comment_id TEXT PRIMARY KEY,
    topic TEXT NOT NULL,
    sentiment TEXT NOT NULL,
    side_effect_flag INTEGER NOT NULL
        CHECK (side_effect_flag IN (0, 1)),
    reason TEXT,
        detected_reactions TEXT,
    content_hash TEXT NOT NULL,
    classified_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (comment_id)
        REFERENCES comments(comment_id)
);

CREATE TABLE IF NOT EXISTS fda_reactions (
    active_ingredient TEXT NOT NULL,
    reaction TEXT NOT NULL,
    report_count INTEGER NOT NULL,
    fetched_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (active_ingredient, reaction)
);
    """)

    # Database migration
    columns = conn.execute(
        "PRAGMA table_info(classifications)"
    ).fetchall()

    column_names = [row["name"] for row in columns]

    if "detected_reactions" not in column_names:
        conn.execute("""
            ALTER TABLE classifications
            ADD COLUMN detected_reactions TEXT
        """)

        print("Migration: detected_reactions added.")

    conn.commit()
    conn.close()

    print("Database initialized successfully.")


if __name__ == "__main__":
    init_database()