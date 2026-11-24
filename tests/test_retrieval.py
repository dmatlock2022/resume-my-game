from pathlib import Path

from src.ingestion import ingest_game_data
from src.models import GameEntry, PlayerNote, ProgressItem
from src.retrieval import retrieve_context


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_post_boundary_spoiler_is_withheld():
    progress_file = PROJECT_ROOT / "data" / "sample_progress.json"
    note_file = PROJECT_ROOT / "data" / "player_notes.md"

    data = ingest_game_data(progress_file, note_file)

    result = retrieve_context(
        data["game_entry"],
        data["progress_items"],
        [data["player_note"]],
    )

    safe_values = [
        item.value
        for item in result["progress_items"]
    ]

    assert (
        "The commander reveals the location of the hidden fortress."
        not in safe_values
    )

    reasons = [
        item["reason"]
        for item in result["withheld_items"]
    ]

    assert "beyond confirmed progress boundary" in reasons


def test_unknown_position_spoiler_is_withheld():
    progress_file = PROJECT_ROOT / "data" / "sample_progress.json"
    note_file = PROJECT_ROOT / "data" / "player_notes.md"

    data = ingest_game_data(progress_file, note_file)

    result = retrieve_context(
        data["game_entry"],
        data["progress_items"],
        [data["player_note"]],
    )

    reasons = [
        item["reason"]
        for item in result["withheld_items"]
    ]

    assert "unknown progress position" in reasons


def test_only_selected_game_context_is_returned():
    selected_game = GameEntry(
        game_entry_id="game-001",
        game_title="Example Game",
        player_session_context="prototype-player",
        progress_label="Chapter 4",
        progress_order=4,
    )

    selected_item = ProgressItem(
        item_id="item-001",
        game_entry_id="game-001",
        category="objective",
        value="Reach the Northern Gate",
        source_id="source-001",
        progress_position=4,
        spoiler_sensitive=True,
    )

    other_game_item = ProgressItem(
        item_id="item-002",
        game_entry_id="game-002",
        category="objective",
        value="This belongs to another game",
        source_id="source-002",
        progress_position=2,
        spoiler_sensitive=False,
    )

    selected_note = PlayerNote(
        note_id="note-001",
        game_entry_id="game-001",
        note_text="Upgrade healing ability next.",
        source_id="source-003",
        created_at="2026-11-24",
    )

    other_game_note = PlayerNote(
        note_id="note-002",
        game_entry_id="game-002",
        note_text="This belongs to another game.",
        source_id="source-004",
        created_at="2026-11-24",
    )

    result = retrieve_context(
        selected_game,
        [selected_item, other_game_item],
        [selected_note, other_game_note],
    )

    assert len(result["progress_items"]) == 1
    assert result["progress_items"][0].game_entry_id == "game-001"

    assert len(result["player_notes"]) == 1
    assert result["player_notes"][0].game_entry_id == "game-001"


def test_source_reference_remains_attached():
    progress_file = PROJECT_ROOT / "data" / "sample_progress.json"
    note_file = PROJECT_ROOT / "data" / "player_notes.md"

    data = ingest_game_data(progress_file, note_file)

    original_source_ids = {
        item.source_id
        for item in data["progress_items"]
    }

    result = retrieve_context(
        data["game_entry"],
        data["progress_items"],
        [data["player_note"]],
    )

    for item in result["progress_items"]:
        assert item.source_id in original_source_ids

    for withheld in result["withheld_items"]:
        assert withheld["item"].source_id in original_source_ids