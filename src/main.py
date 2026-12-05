import argparse
from pathlib import Path

from src.briefing import format_briefing, generate_briefing
from src.pipeline import run_pipeline
from src.review import resolve_conflict, review_candidate


def replace_candidate(candidates, updated_candidate):
    """Replace one candidate with its reviewed version."""

    return [
        updated_candidate
        if candidate.candidate_id == updated_candidate.candidate_id
        else candidate
        for candidate in candidates
    ]


def demo_ai_generator(prompt):
    """
    Deterministic stand-in for an external AI model.

    This lets the prototype demonstrate the AI-processing,
    review, and regeneration workflow without requiring
    credentials or an external service.
    """

    return (
        "You appear to be at Chapter 4 and preparing to "
        "reach the Northern Gate."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Resume My Game prototype"
    )

    ai_group = parser.add_mutually_exclusive_group()

    ai_group.add_argument(
        "--demo-ai",
        action="store_true",
        help="Use the deterministic AI demonstration response",
    )

    ai_group.add_argument(
        "--live-ai",
        action="store_true",
        help="Use the optional configured OpenAI API adapter",
    )

    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]

    progress_file = (
        project_root / "data" / "sample_progress.json"
    )

    note_file = (
        project_root / "data" / "player_notes.md"
    )

    additional_file = (
        project_root
        / "data"
        / "additional_progress.json"
    )

    text_generator = None

    if args.demo_ai:
        text_generator = demo_ai_generator

    result = run_pipeline(
        progress_file,
        note_file,
        additional_progress_files=[
            additional_file
        ],
        live_ai=args.live_ai,
        text_generator=text_generator,
    )

    game = result["ingested"]["game_entry"]
    candidates = result["candidates"]

    print("\nResume My Game - Final Prototype")
    print("--------------------------------")
    print(f"Game: {game.game_title}")
    print(f"Confirmed Progress: {game.progress_label}")

    if args.live_ai:
        print("AI Mode: Live external model")

    elif args.demo_ai:
        print(
            "AI Mode: Deterministic demonstration "
            "(no external model)"
        )

    else:
        print("AI Mode: Source-supported only")

    print("\nINITIAL RE-ENTRY BRIEFING")
    print(format_briefing(result["briefing"]))

    review_actions = []

    # Resolve the synthetic equipment conflict.
    equipment_conflicts = [
        candidate
        for candidate in candidates
        if candidate.category == "equipment"
        and candidate.status == "Conflicting"
    ]

    if equipment_conflicts:
        chosen = next(
            (
                candidate
                for candidate in equipment_conflicts
                if candidate.candidate_value == "Iron Sword"
            ),
            equipment_conflicts[0],
        )

        candidates, actions = resolve_conflict(
            candidates,
            chosen.candidate_id,
        )

        review_actions.extend(actions)

    # Demonstrate a player correction.
    note_candidate = next(
        (
            candidate
            for candidate in candidates
            if candidate.category == "player_note"
        ),
        None,
    )

    if note_candidate:
        corrected_note, action = review_candidate(
            note_candidate,
            "correct",
            (
                "Upgrade the healing ability next, then "
                "check the Northern Gate."
            ),
        )

        candidates = replace_candidate(
            candidates,
            corrected_note,
        )

        review_actions.append(action)

    # AI-generated information requires player approval.
    ai_candidate = next(
        (
            candidate
            for candidate in candidates
            if candidate.support_type == "AI Inferred"
        ),
        None,
    )

    if ai_candidate:
        reviewed_ai, action = review_candidate(
            ai_candidate,
            "accept",
        )

        candidates = replace_candidate(
            candidates,
            reviewed_ai,
        )

        review_actions.append(action)

    regenerated = generate_briefing(
        game,
        candidates,
        result["retrieved"]["withheld_items"],
    )

    print("\n\nPLAYER REVIEW ACTIONS")
    print("---------------------")

    for action in review_actions:
        print(
            f"- {action.action.upper()} "
            f"(previous value preserved)"
        )

    print("\nREGENERATED RE-ENTRY BRIEFING")
    print(format_briefing(regenerated))

    print("\nVALIDATION SUMMARY")
    print("------------------")

    print(
        f"Original Source Records Preserved: "
        f"{len(result['ingested']['source_records'])}"
    )

    print(
        f"Safe Context Items: "
        f"{len(result['retrieved']['progress_items'])}"
    )

    print(
        f"Spoiler-Sensitive Items Withheld: "
        f"{len(result['retrieved']['withheld_items'])}"
    )

    print(
        f"Player Review Actions Recorded: "
        f"{len(review_actions)}"
    )


if __name__ == "__main__":
    main()