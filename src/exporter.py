import os
import csv
import json


OUTPUT_DIR = "output"


def export_txt(filename, title, data):
    path = os.path.join(OUTPUT_DIR, filename)

    with open(path, "w", encoding="utf-8") as file:
        file.write(title + "\n")
        file.write("=" * 60 + "\n")

        for index, entry in enumerate(data, start=1):
            username = entry["username"]
            status = entry.get("status", "unchecked")
            file.write(f"{index:>4}. {username:<35} [{status}]\n")

    print(f"Saved TXT -> {path}")


def export_csv(filename, data):
    path = os.path.join(OUTPUT_DIR, filename)

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Username", "Status"])

        for entry in data:
            writer.writerow([entry["username"], entry.get("status", "unchecked")])

    print(f"Saved CSV -> {path}")


def export_stats(stats):
    path = os.path.join(OUTPUT_DIR, "stats.json")

    with open(path, "w", encoding="utf-8") as file:
        json.dump(stats, file, indent=4)

    print(f"Saved Stats -> {path}")