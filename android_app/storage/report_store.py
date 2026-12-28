import json
import os


def save_report(user_data_dir, data):
    report_path = os.path.join(user_data_dir, "report.json")

    try:
        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        return "REPORT SAVED SUCCESSFULLY"

    except Exception as error:
        return "REPORT SAVE ERROR: " + str(error)
