
import requests
from database import get_connection, init_database

API_URL = "https://api.fda.gov/drug/event.json"


def fetch_reactions(ingredient, limit=10):

    params = {
        "search": (
            f'patient.drug.openfda.substance_name:"{ingredient}"'
        ),
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": limit
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()["results"]


def save_reactions(ingredient, reactions):

    conn = get_connection()

    try:
        with conn:
            conn.execute("""
                DELETE FROM fda_reactions
                WHERE active_ingredient = ?
            """, (ingredient,))

            for item in reactions:
                conn.execute("""
                    INSERT INTO fda_reactions (
                        active_ingredient,
                        reaction,
                        report_count
                    )
                    VALUES (?, ?, ?)
                """, (
                    ingredient,
                    item["term"],
                    item["count"]
                ))
    finally:
        conn.close()


def update_all_reactions():
    init_database()

    conn = get_connection()

    try:
        ingredients = conn.execute("""
            SELECT DISTINCT active_ingredient
            FROM products
            WHERE active_ingredient IS NOT NULL
              AND TRIM(active_ingredient) != ''
        """).fetchall()

    finally:
        conn.close()

    updated = 0
    failed = 0

    print("\n--- FDA Data Collection ---")

    for row in ingredients:
        ingredient = row[0]

        print(f"\nFetching: {ingredient}")

        try:
            reactions = fetch_reactions(ingredient)
            save_reactions(ingredient, reactions)

            print(f"Saved {len(reactions)} reactions")

            updated += 1

        except Exception as error:
            print(f"ERROR: {error}")
            failed += 1

    print("\n--- FDA Update Summary ---")
    print(f"Updated ingredients: {updated}")
    print(f"Failed ingredients: {failed}")

    if failed > 0:
        raise RuntimeError(
            f"FDA update failed for {failed} ingredient(s)"
        )

if __name__ == "__main__":
    update_all_reactions()
