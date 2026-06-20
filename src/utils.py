import os


def ensure_output_directory():
    os.makedirs("output", exist_ok=True)


def print_banner():
    print("\n" + "=" * 60)
    print("        INSTAGRAM FOLLOW ANALYZER")
    print("=" * 60)