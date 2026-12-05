from typing import Callable, List, Optional

from src.ai_processing import generate_candidates
from src.briefing import generate_briefing
from src.ingestion import ingest_game_data
from src.retrieval import retrieve_context


def run_pipeline(
    progress_file: str,
    note_file: str,
    additional_progress_files: Optional[List[str]] = None,
    live_ai: bool = False,
    text_generator: Optional[Callable[[str], str]] = None,
) -> dict:
    """Run the Resume My Game pipeline through briefing generation."""

    ingested = ingest_game_data(
        progress_file,
        note_file,
        additional_progress_files=additional_progress_files,
    )

    retrieved = retrieve_context(
        ingested["game_entry"],
        ingested["progress_items"],
        [ingested["player_note"]],
    )

    candidates = generate_candidates(
        retrieved,
        live_ai=live_ai,
        text_generator=text_generator,
    )

    briefing = generate_briefing(
        ingested["game_entry"],
        candidates,
        retrieved["withheld_items"],
    )

    return {
        "ingested": ingested,
        "retrieved": retrieved,
        "candidates": candidates,
        "briefing": briefing,
    }