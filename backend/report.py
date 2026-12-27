import json
from pathlib import Path
from datetime import datetime

REPORT_DIR = Path(__file__).resolve().parent.parent / "reports"


def save_report(report):
    if report is None:
        return None

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    file_path = REPORT_DIR / f"report_{timestamp}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"\nReport saved at: {file_path}")

    return file_path


def handle_report(report):
    if report is None:
        return

    print(json.dumps(report, indent=4))

    while True:
        choice = input(
            "\nSave analysis report? (y/n): "
        ).strip().lower()

        if choice == "y":
            save_report(report)
            break

        elif choice == "n":
            print("Report not saved.")
            break

        else:
            print("Please enter y or n.")
