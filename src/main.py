from pathlib import Path

from src.ingestion import ingest_game_data
from src.retrieval import retrieve_context


def main():
    project_root = Path(__file__).resolve().parents[1]

    progress_file = project_root / "data" / "sample_progress.json"
    note_file = project_root / "data" / "player_notes.md"

    ingested_data = ingest_game_data(
        progress_file,
        note_file,
    )

    game = ingested_data["game_entry"]

    retrieved_context = retrieve_context(
        game,
        ingested_data["progress_items"],
        [ingested_data["player_note"]],
    )

    print("\nResume My Game - Checkpoint 3 Prototype")
    print("---------------------------------------")
    print(f"Game: {game.game_title}")
    print(f"Confirmed Progress: {game.progress_label}")

    print("\nSafe Retrieved Context:")

    for item in retrieved_context["progress_items"]:
        print(
            f"- [{item.category}] {item.value} "
            f"(Source: {item.source_id})"
        )

    print("\nPlayer Notes:")

    for note in retrieved_context["player_notes"]:
        print(note.note_text)

    print("Withheld Spoiler-Sensitive Context:")

    for withheld in retrieved_context["withheld_items"]:
        item = withheld["item"]
        reason = withheld["reason"]

        print(f"- [{item.category}] WITHHELD ({reason})")

    print(
        f"\nSafe Items Returned: "
        f"{len(retrieved_context['progress_items'])}"
    )

    print(
        f"Items Withheld: "
        f"{len(retrieved_context['withheld_items'])}"
    )

    print(
        f"Source Records Preserved: "
        f"{len(ingested_data['source_records'])}"
    )


if __name__ == "__main__":
    main()