from pathlib import Path
from datetime import datetime, timezone
import json

PROJECT = Path(__file__).resolve().parent.parent
MEMORY = PROJECT / "ai_engine" / "memory.json"
PROPOSALS = PROJECT / "ai_engine" / "proposals"

EXCLUDED = {
    "developer.py",
    "improver.py",
    "tester.py",
    "main.python main.py"
}


def create_proposals():
    print("\n=== YAZAN AI IMPROVEMENT ENGINE ===")
    print("Reviewing project files...\n")

    PROPOSALS.mkdir(parents=True, exist_ok=True)

    if MEMORY.exists():
        data = json.loads(MEMORY.read_text(encoding="utf-8"))
    else:
        data = {}

    existing = set()

    for proposal_file in PROPOSALS.glob("proposal_*.json"):
        try:
            proposal = json.loads(
                proposal_file.read_text(encoding="utf-8")
            )
            existing.add(proposal.get("file"))
        except (OSError, json.JSONDecodeError):
            continue

    proposals = []
    folders = [PROJECT, PROJECT / "android_app"]

    for folder in folders:
        if not folder.exists():
            continue

        for file in sorted(folder.glob("*.py")):
            if file.name in EXCLUDED:
                continue

            relative = str(file.relative_to(PROJECT))

            if relative in existing:
                print(f"[SKIP] Already proposed: {relative}")
                continue

            proposal = {
                "id": f"proposal_{len(list(PROPOSALS.glob('proposal_*.json'))) + len(proposals) + 1}",
                "file": relative,
                "type": "code_review",
                "status": "pending",
                "suggestion": "Review this file for possible improvements.",
                "created_at": datetime.now(timezone.utc).isoformat()
            }

            proposals.append(proposal)

    for proposal in proposals:
        output = PROPOSALS / f"{proposal['id']}.json"
        output.write_text(
            json.dumps(proposal, indent=4),
            encoding="utf-8"
        )
        print(f"[NEW] {proposal['file']}")

    data.setdefault("improvement_proposals", [])

    known_ids = {
        item.get("id")
        for item in data["improvement_proposals"]
        if isinstance(item, dict)
    }

    for proposal in proposals:
        if proposal["id"] not in known_ids:
            data["improvement_proposals"].append(proposal)

    temporary = MEMORY.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8"
    )
    temporary.replace(MEMORY)

    print(f"\nNew proposals: {len(proposals)}")
    print(f"Existing proposals: {len(existing)}")
    print("Original project files were not modified.")


if __name__ == "__main__":
    create_proposals()

