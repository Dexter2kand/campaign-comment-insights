
import pandas as pd
from pathlib import Path


def load_csv(file_path, required_columns):

    df = pd.read_csv(
        file_path,
        dtype=str,
        encoding="utf-8-sig",
        keep_default_na=False
    )

    df.columns = df.columns.str.strip()

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"{file_path}: Missing columns: {missing}"
        )

    print(f"\nFile: {file_path.name}")
    print(f"Original rows: {len(df)}")

    for column in df.columns:
        df[column] = df[column].str.strip()

    duplicates = df.duplicated().sum()

    df = df.drop_duplicates()

    print(f"Exact duplicates removed: {duplicates}")
    print(f"Remaining rows: {len(df)}")

    return df


def load_delivery(folder):

    folder = Path(folder)

    products = load_csv(
        folder / "products.csv",
        ["product_id", "name", "active_ingredient"]
    )

    campaigns = load_csv(
        folder / "campaigns.csv",
        ["campaign_id", "product_id", "name"]
    )

    posts = load_csv(
        folder / "posts.csv",
        ["post_id", "campaign_id"]
    )

    comments = load_csv(
        folder / "comments.csv",
        ["comment_id", "post_id", "text", "edited_at"]
    )

    orphan_comments = comments[
        ~comments["post_id"].isin(posts["post_id"])
    ]

    print("\n--- Data Quality Report ---")
    print(f"Products: {len(products)}")
    print(f"Campaigns: {len(campaigns)}")
    print(f"Posts: {len(posts)}")
    print(f"Unique comment rows: {len(comments)}")
    print(
        f"Potential orphan comments: "
        f"{len(orphan_comments)}"
    )

    if not orphan_comments.empty:
        print("\nComments requiring relationship checks:")
        print(
            orphan_comments[
                ["comment_id", "post_id", "text"]
            ].to_string(index=False)
        )

    return products, campaigns, posts, comments


if __name__ == "__main__":

    load_delivery("tests/fixtures/delivery_1")
