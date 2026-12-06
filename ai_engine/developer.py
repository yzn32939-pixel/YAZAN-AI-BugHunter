
from pathlib import Path
from datetime import datetime, timezone
import ast
import json

PROJECT = Path(__file__).resolve().parent.parent
MEMORY = PROJECT / "ai_engine" / "memory.json"


def analyze_project():
    print("\n=== YAZAN AI DEVELOPER ===")
    print("Starting code analysis...\n")

    files = []

    for folder in [PROJECT, PROJECT / "android_app"]:
        if folder.exists():
            files.extend(folder.glob("*.py"))

    results = []

    for file in sorted(set(files)):
        if file == Path(__file__):
            continue

        relative = str(file.relative_to(PROJECT))

        try:
            source = file.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=relative)

            functions = sum(
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                for node in ast.walk(tree)
            )

            classes = sum(
                isinstance(node, ast.ClassDef)
                for node in ast.walk(tree)
            )

            result = {
                "file": relative,
                "status": "OK",
                "functions": functions,
                "classes": classes
            }

            print(f"[OK] {relative}")
            print(f"     Functions: {functions}")
            print(f"     Classes: {classes}")

        except SyntaxError as error:
            result = {
                "file": relative,
                "status": "ERROR",
                "line": error.lineno,
                "message": error.msg
            }

            print(f"[ERROR] {relative}: {error.msg}")

        results.append(result)

    try:
        if MEMORY.exists():
            data = json.loads(MEMORY.read_text(encoding="utf-8"))
        else:
            data = {
                "project": "YAZAN AI BUG HUNTER",
                "engine": "SELF-EVOLVING ENGINE",
                "version": "1.0",
                "analysis_history": [],
                "improvement_proposals": [],
                "approved_changes": [],
                "rejected_changes": []
            }

        record = {
            "date": datetime.now(timezone.utc).isoformat(),
            "results": results
        }

        data.setdefault("analysis_history", []).append(record)
        data["analysis_history"] = data["analysis_history"][-100:]

        temporary = MEMORY.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )
        temporary.replace(MEMORY)

        print("\nMemory updated successfully.")

    except Exception as error:
        print(f"\nMemory error: {error}")

    print("\nAnalysis completed.")


if __name__ == "__main__":
    analyze_project()


