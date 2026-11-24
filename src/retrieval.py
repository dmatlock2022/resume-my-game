from typing import List

from src.models import GameEntry, PlayerNote, ProgressItem


def retrieve_context(
    game_entry: GameEntry,
    progress_items: List[ProgressItem],
    player_notes: List[PlayerNote],
) -> dict:
    """
    Retrieve context for one selected game and apply
    the confirmed spoiler boundary.
    """

    selected_items = [
        item
        for item in progress_items
        if item.game_entry_id == game_entry.game_entry_id
    ]

    selected_notes = [
        note
        for note in player_notes
        if note.game_entry_id == game_entry.game_entry_id
    ]

    safe_items = []
    withheld_items = []

    for item in selected_items:
        # Non-spoiler-sensitive information can be returned normally.
        if not item.spoiler_sensitive:
            safe_items.append(item)
            continue

        # Spoiler-sensitive information with an unknown position
        # should not be included as normal context.
        if item.progress_position is None:
            withheld_items.append(
                {
                    "item": item,
                    "reason": "unknown progress position",
                }
            )
            continue

        # Anything beyond the player's confirmed progress is withheld.
        if item.progress_position > game_entry.progress_order:
            withheld_items.append(
                {
                    "item": item,
                    "reason": "beyond confirmed progress boundary",
                }
            )
            continue

        safe_items.append(item)

    return {
        "game_entry": game_entry,
        "progress_items": safe_items,
        "player_notes": selected_notes,
        "withheld_items": withheld_items,
    }