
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


if __name__ == "__main__":

    init_database()

    ingredient = "IBUPROFEN"

    reactions = fetch_reactions(ingredient)

    save_reactions(ingredient, reactions)

    for item in reactions:
        print(item["term"], item["count"])
