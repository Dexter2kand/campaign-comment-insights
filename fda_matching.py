import json

from database import get_connection, init_database


def match_reactions():

    init_database()
    conn = get_connection()

    try:

        comments = conn.execute("""
            SELECT
                c.comment_id,
                c.text,
                pr.name AS product,
                pr.active_ingredient,
                cl.detected_reactions

            FROM comments c

            JOIN classifications cl
                ON c.comment_id = cl.comment_id
                AND c.content_hash = cl.content_hash

            LEFT JOIN posts p
                ON c.post_id = p.post_id

            LEFT JOIN campaigns ca
                ON p.campaign_id = ca.campaign_id

            LEFT JOIN products pr
                ON ca.product_id = pr.product_id

            WHERE cl.side_effect_flag = 1
        """).fetchall()

        results = []

        for comment in comments:

            ingredient = comment["active_ingredient"]

            reactions = json.loads(
                comment["detected_reactions"] or "[]"
            )
            if not reactions:

                results.append({
                    "comment_id": comment["comment_id"],
                    "product": comment["product"],
                    "active_ingredient": ingredient,
                    "reaction": None,
                    "status": "UNSPECIFIED_REACTION",
                    "report_count": None
                })

                continue

            for reaction in reactions:

                match = conn.execute("""
                    SELECT report_count
                    FROM fda_reactions
                    WHERE UPPER(active_ingredient) = UPPER(?)
                    AND UPPER(reaction) = UPPER(?)
                """, (ingredient, reaction)).fetchone()

                if not ingredient:
                    status = "UNKNOWN_PRODUCT"
                elif match:
                    status = "MATCH_FOUND"
                else:
                    status = "NO_MATCH_IN_CACHED_DATA"

                results.append({
                    "comment_id": comment["comment_id"],
                    "product": comment["product"],
                    "active_ingredient": ingredient,
                    "reaction": reaction,
                    "status": status,
                    "report_count": (
                        match["report_count"] if match else None
                    )
                })

        return results

    finally:
        conn.close()


if __name__ == "__main__":

    results = match_reactions()

    print("\n--- FDA Reaction Matching ---")

    for result in results:
        print(json.dumps(result, indent=4))