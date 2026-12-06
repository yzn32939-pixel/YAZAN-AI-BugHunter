from pathlib import Path
import ast
import json

PROJECT = Path(__file__).resolve().parent.parent
PROPOSALS = PROJECT / "ai_engine" / "proposals"


def test_proposals():
    print("\n=== YAZAN AI PROPOSAL TESTER ===\n")

    if not PROPOSALS.exists():
        print("[ERROR] Proposals folder not found.")
        return

    files = sorted(PROPOSALS.glob("proposal_*.json"))

    if not files:
        print("[INFO] No proposals found.")
        return

    passed = 0
    failed = 0

    for proposal_file in files:
        try:
            proposal = json.loads(
                proposal_file.read_text(encoding="utf-8")
            )

            relative = proposal.get("file")
            if not relative:
                raise ValueError("Missing target file")

            target = (PROJECT / relative).resolve()

            if not target.is_relative_to(PROJECT.resolve()):
                raise ValueError("Invalid file path")

            if not target.is_file():
                raise FileNotFoundError(relative)

            if target.suffix == ".py":
                ast.parse(
                    target.read_text(encoding="utf-8"),
                    filename=relative
                )

            print(f"[PASS] {proposal_file.name} -> {relative}")
            passed += 1

        except Exception as error:
            print(f"[FAIL] {proposal_file.name}: {error}")
            failed += 1

    print("\n=== TEST SUMMARY ===")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("No project files were modified.")


if __name__ == "__main__":
    test_proposals()


