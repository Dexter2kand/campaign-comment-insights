
"""
Loads cleaned CSV data into the SQLite database.
Detects new, updated, and unchanged records.
Prevents duplicate records using IDs and content hashes.
"""


import hashlib

from database import get_connection, init_database
from data_cleaning import load_delivery


def generate_hash(text):
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def import_delivery(folder):

    products, campaigns, posts, comments = (
        load_delivery(folder)
    )

    init_database()

    conn = get_connection()

    try:
        with conn:

            for row in products.to_dict("records"):
                conn.execute("""
                    INSERT INTO products
                    (product_id, name, active_ingredient)
                    VALUES (?, ?, ?)
                    ON CONFLICT(product_id) DO UPDATE SET
                        name = excluded.name,
                        active_ingredient = excluded.active_ingredient
                """, (
                    row["product_id"],
                    row["name"],
                    row["active_ingredient"]
                ))

            for row in campaigns.to_dict("records"):
                conn.execute("""
                    INSERT INTO campaigns
                    (campaign_id, product_id, name)
                    VALUES (?, ?, ?)
                    ON CONFLICT(campaign_id) DO UPDATE SET
                        product_id = excluded.product_id,
                        name = excluded.name
                """, (
                    row["campaign_id"],
                    row["product_id"],
                    row["name"]
                ))

            for row in posts.to_dict("records"):
                conn.execute("""
                    INSERT INTO posts
                    (post_id, campaign_id)
                    VALUES (?, ?)
                    ON CONFLICT(post_id) DO UPDATE SET
                        campaign_id = excluded.campaign_id
                """, (
                    row["post_id"],
                    row["campaign_id"]
                ))

            new_count = 0
            updated_count = 0
            unchanged_count = 0
            orphan_count = 0

            for row in comments.to_dict("records"):

                comment_id = row["comment_id"]
                post_id = row["post_id"]
                text = row["text"]
                edited_at = row["edited_at"]

                content_hash = generate_hash(text)

                post_exists = conn.execute("""
                    SELECT 1 FROM posts
                    WHERE post_id = ?
                """, (post_id,)).fetchone()

                if not post_exists:
                    orphan_count += 1
                    post_id = None

                existing = conn.execute("""
                    SELECT content_hash FROM comments
                    WHERE comment_id = ?
                """, (comment_id,)).fetchone()

                if existing is None:
                    new_count += 1

                elif existing["content_hash"] != content_hash:
                    updated_count += 1

                else:
                    unchanged_count += 1

                conn.execute("""
                    INSERT INTO comments
                    (
                        comment_id,
                        post_id,
                        text,
                        edited_at,
                        content_hash
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(comment_id) DO UPDATE SET
                        post_id = excluded.post_id,
                        text = excluded.text,
                        edited_at = excluded.edited_at,
                        content_hash = excluded.content_hash
                """, (
                    comment_id,
                    post_id,
                    text,
                    edited_at,
                    content_hash
                ))

        print("\n--- Import Summary ---")
        print(f"New comments: {new_count}")
        print(f"Updated comments: {updated_count}")
        print(f"Unchanged comments: {unchanged_count}")
        print(f"Orphan comments: {orphan_count}")
        print("Import completed successfully.")

    finally:
        conn.close()


if __name__ == "__main__":
    import_delivery("tests/fixtures/delivery_1")
