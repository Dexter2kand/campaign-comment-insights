import json

from database import get_connection, init_database
from classifier import classify_comment


def process_comments():

    init_database()

    conn = get_connection()

    try:

        comments = conn.execute("""
            SELECT
                c.comment_id,
                c.text,
                c.content_hash
            FROM comments c
            WHERE NOT EXISTS (
                SELECT 1
                FROM classifications cl
                WHERE cl.comment_id = c.comment_id
                AND cl.content_hash = c.content_hash
                AND cl.detected_reactions IS NOT NULL
            )
        """).fetchall()

        total = len(comments)

        processed = 0
        flagged = 0
        failed = 0

        print(f"\nComments requiring analysis: {total}")

        for index, comment in enumerate(comments, 1):

            comment_id = comment["comment_id"]

            print(f"\n[{index}/{total}] {comment_id}")
            print(comment["text"])

            try:

                result = classify_comment(comment["text"])

                reactions = json.dumps(
                    result["detected_reactions"],
                    ensure_ascii=False
                )

                with conn:

                    conn.execute("""
                        INSERT INTO classifications (
                            comment_id,
                            content_hash,
                            topic,
                            sentiment,
                            side_effect_flag,
                            reason,
                            detected_reactions
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)

                        ON CONFLICT(comment_id)
                        DO UPDATE SET
                            content_hash = excluded.content_hash,
                            topic = excluded.topic,
                            sentiment = excluded.sentiment,
                            side_effect_flag = excluded.side_effect_flag,
                            reason = excluded.reason,
                            detected_reactions = excluded.detected_reactions,
                            classified_at = CURRENT_TIMESTAMP
                    """, (
                        comment_id,
                        comment["content_hash"],
                        result["topic"],
                        result["sentiment"],
                        int(result["side_effect_flag"]),
                        result["reason"],
                        reactions
                    ))

                processed += 1

                if result["side_effect_flag"]:
                    flagged += 1

                print("Topic:", result["topic"])
                print("Sentiment:", result["sentiment"])
                print("Safety flag:", result["side_effect_flag"])
                print("Reactions:", result["detected_reactions"])

            except Exception as error:

                failed += 1
                print(f"ERROR: {error}")

        print("\n--- AI Processing Summary ---")
        print(f"Processed: {processed}")
        print(f"Flagged for review: {flagged}")
        print(f"Failed: {failed}")

        if failed > 0:
            raise RuntimeError(
                f"AI analysis failed for {failed} comment(s)"
            )

    finally:
        conn.close()


if __name__ == "__main__":

    process_comments()