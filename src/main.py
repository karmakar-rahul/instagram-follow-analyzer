import argparse
import os

from parser import load_followers
from parser import load_following

from analyzer import calculate_results

from exporter import export_txt
from exporter import export_csv
from exporter import export_stats

from excel_exporter import export_excel

from status_checker import check_usernames_bulk

from utils import ensure_output_directory
from utils import print_banner


DATA_DIR = "data"

FOLLOWERS_FILE = "followers_1.json"
FOLLOWING_FILE = "following.json"


def parse_args():
    parser = argparse.ArgumentParser(description="Instagram Follow Analyzer")
    parser.add_argument(
        "--check-status",
        action="store_true",
        help="Check live account status (active/dead) for accounts you follow. "
             "Slow and rate-limited by Instagram - use --max-checks to bound it.",
    )
    parser.add_argument(
        "--max-checks",
        type=int,
        default=50,
        help="Max number of NEW (uncached) usernames to status-check this run (default: 50).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=2.0,
        help="Seconds to wait between live status checks (default: 2.0).",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    print_banner()
    ensure_output_directory()

    followers_path = os.path.join(DATA_DIR, "connections", "followers_and_following", FOLLOWERS_FILE)
    following_path = os.path.join(DATA_DIR, "connections", "followers_and_following", FOLLOWING_FILE)

    if not os.path.exists(followers_path):
        print(f"ERROR: Missing file -> {followers_path}")
        return
    if not os.path.exists(following_path):
        print(f"ERROR: Missing file -> {following_path}")
        return

    print("\nLoading Instagram data...\n")
    followers = load_followers(followers_path)
    following = load_following(following_path)

    print(f"Followers Loaded : {len(followers)}")
    print(f"Following Loaded : {len(following)}")

    status_map = {}
    if args.check_status:
        print(f"\nChecking live account status for accounts you follow "
              f"(max {args.max_checks} new checks, {args.delay}s delay)...\n")

        def progress(done, total, username, status):
            print(f"  [{done}/{total}] {username:<30} -> {status}")

        status_map = check_usernames_bulk(
            following,
            delay=args.delay,
            max_checks=args.max_checks,
            progress_callback=progress,
        )

    print("\nAnalyzing relationships...\n")
    results = calculate_results(followers, following, status_map=status_map)
    stats = results["stats"]

    print("=" * 60)
    print(f"Followers                 : {stats['followers_count']}")
    print(f"Following                 : {stats['following_count']}")
    print(f"Mutuals                   : {stats['mutuals_count']}")
    print(f"Not Following You Back    : {stats['not_following_back_count']}")
    print(f"You Don't Follow Back     : {stats['you_dont_follow_back_count']}")
    print(f"Follow Back Ratio         : {stats['follow_back_ratio']}%")
    if args.check_status:
        print(f"Active (followed)         : {stats['active_count']}")
        print(f"Dead (followed)           : {stats['dead_count']}")
        print(f"Unknown/Unchecked         : {stats['unknown_or_unchecked_count']}")
    print("=" * 60)

    export_txt("not_following_back.txt", "Accounts Not Following You Back", results["not_following_back"])
    export_txt("mutuals.txt", "Mutual Followers", results["mutuals"])
    export_txt("you_dont_follow_back.txt", "Followers You Don't Follow Back", results["you_dont_follow_back"])

    export_csv("not_following_back.csv", results["not_following_back"])
    export_csv("mutuals.csv", results["mutuals"])
    export_csv("you_dont_follow_back.csv", results["you_dont_follow_back"])

    export_excel(
        "instagram_report.xlsx",
        results["mutuals"],
        results["not_following_back"],
        results["you_dont_follow_back"],
        stats,
    )

    export_stats(stats)

    print("\nAnalysis Complete.")
    print("Results saved in /output folder.\n")
    if not args.check_status:
        print("Tip: run with --check-status to flag dead/inactive accounts in the report")
        print("     (e.g. python main.py --check-status --max-checks 100)\n")


if __name__ == "__main__":
    main()