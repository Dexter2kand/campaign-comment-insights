"""
Exports classified comments from SQLite to CSV.
Uses the exact output columns required by WEFRA.
"""

import pandas as pd
from pathlib import Path
from database import get_connection


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "classified_comments.csv"


def export_results():

    OUTPUT_DIR.mkdir(exist_ok=True)

    conn = get_connection()

    try:

        query = """
        SELECT
            c.comment_id,
            cl.topic,
            cl.sentiment,
            cl.side_effect_flag,
            cl.reason
        FROM comments c
        JOIN classifications cl
            ON c.comment_id = cl.comment_id
            AND c.content_hash = cl.content_hash
        ORDER BY c.comment_id
        """

        df = pd.read_sql_query(query, conn)

        df["side_effect_flag"] = df["side_effect_flag"].map({
            1: "true",
            0: "false"
        })

        df.to_csv(
            OUTPUT_FILE,
            index=False,
            encoding="utf-8"
        )

        print("\n--- Export Summary ---")
        print(f"Exported comments: {len(df)}")
        print(f"Output file: {OUTPUT_FILE}")

    finally:
        conn.close()


if __name__ == "__main__":

    export_results()