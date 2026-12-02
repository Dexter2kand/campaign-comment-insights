import argparse
from export_results import export_results
from data_loader import import_delivery
from analysis_pipeline import process_comments
from fda_api import update_all_reactions


def main():
    parser = argparse.ArgumentParser(
        description="Campaign Comment Insights Pipeline"
    )

    parser.add_argument(
        "--delivery",
        required=True,
        help="Path to the CSV delivery folder"
    )

    args = parser.parse_args()

    print("\n=== CAMPAIGN COMMENT INSIGHTS ===")

    print("\n[1/4] Importing data...")
    import_delivery(args.delivery)

    print("\n[2/4] Running AI analysis...")
    process_comments()

    print("\n[3/4] Updating FDA intelligence...")
    update_all_reactions()
    print("\n[4/4] Exporting classified comments...")
    export_results()
    print("\n=== PIPELINE EXECUTION FINISHED ===")


if __name__ == "__main__":
    main()