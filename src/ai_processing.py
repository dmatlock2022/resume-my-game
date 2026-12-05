import os
from typing import Callable, List, Optional
from uuid import uuid4

from src.knowledge import find_conflicting_item_ids
from src.models import CandidateContextItem


def build_ai_prompt(retrieved_context: dict) -> str:
    """
    Build a prompt using only context that already passed
    retrieval and spoiler-boundary controls.
    """

    game = retrieved_context["game_entry"]
    progress_items = retrieved_context["progress_items"]
    player_notes = retrieved_context["player_notes"]

    conflict_ids = find_conflicting_item_ids(progress_items)

    safe_lines = []

    for item in progress_items:
        if item.item_id not in conflict_ids:
            safe_lines.append(
                f"{item.category}: {item.value}"
            )

    for note in player_notes:
        safe_lines.append(
            f"player note: {note.note_text.strip()}"
        )

    context_text = "\n".join(safe_lines)

    return f"""
You are helping a player return to an unfinished video game.

Use ONLY the safe context supplied below.

Write exactly one short sentence summarizing where the player
appears to be and what they were doing.

Rules:
- Do not invent missing facts.
- Do not mention future events or spoilers.
- Do not give gameplay advice.
- Do not make decisions for the player.
- Do not resolve conflicting information.
- If the supplied information is not enough, say that clearly.

Game: {game.game_title}
Confirmed progress: {game.progress_label}

Safe context:
{context_text}
""".strip()


class OpenAITextGenerator:
    """Optional live AI generator using the OpenAI Responses API."""

    def __init__(self):
        from openai import OpenAI

        self.client = OpenAI()
        self.model = os.getenv(
            "OPENAI_MODEL",
            "gpt-6-luna",
        )

    def generate(self, prompt: str) -> str:
        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )

        return response.output_text.strip()


def generate_candidates(
    retrieved_context: dict,
    live_ai: bool = False,
    text_generator: Optional[Callable[[str], str]] = None,
) -> List[CandidateContextItem]:
    """
    Turn retrieved context into candidate briefing information.

    A real model call is optional so the prototype and tests can
    still run without storing credentials in the repository.
    """

    game = retrieved_context["game_entry"]
    progress_items = retrieved_context["progress_items"]
    player_notes = retrieved_context["player_notes"]
    withheld_items = retrieved_context["withheld_items"]

    candidates = []

    conflict_ids = find_conflicting_item_ids(progress_items)

    progress_source_refs = list(
        dict.fromkeys(
            item.source_id
            for item in progress_items
        )
    )

    candidates.append(
        CandidateContextItem(
            candidate_id=f"candidate-{uuid4().hex[:8]}",
            game_entry_id=game.game_entry_id,
            category="where_left_off",
            candidate_value=f"Confirmed progress: {game.progress_label}.",
            source_references=progress_source_refs,
            support_type="Source Supported",
            status="Unreviewed",
        )
    )

    for item in progress_items:
        status = "Unreviewed"

        if item.item_id in conflict_ids:
            status = "Conflicting"

        candidates.append(
            CandidateContextItem(
                candidate_id=f"candidate-{uuid4().hex[:8]}",
                game_entry_id=game.game_entry_id,
                category=item.category,
                candidate_value=item.value,
                source_references=[item.source_id],
                support_type="Source Supported",
                status=status,
            )
        )

    for note in player_notes:
        candidates.append(
            CandidateContextItem(
                candidate_id=f"candidate-{uuid4().hex[:8]}",
                game_entry_id=game.game_entry_id,
                category="player_note",
                candidate_value=note.note_text.strip(),
                source_references=[note.source_id],
                support_type="Source Supported",
                status="Unreviewed",
            )
        )

    for withheld in withheld_items:
        if withheld["reason"] == "unknown progress position":
            candidates.append(
                CandidateContextItem(
                    candidate_id=f"candidate-{uuid4().hex[:8]}",
                    game_entry_id=game.game_entry_id,
                    category="uncertain",
                    candidate_value=(
                        "A spoiler-sensitive item was withheld because "
                        "its progress position is unknown."
                    ),
                    source_references=[
                        withheld["item"].source_id
                    ],
                    support_type="Uncertain",
                    status="Uncertain",
                )
            )

    ai_text = None

    if text_generator is not None:
        ai_text = text_generator(
            build_ai_prompt(retrieved_context)
        )

    elif live_ai:
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError(
                "OPENAI_API_KEY is required for live AI mode"
            )

        generator = OpenAITextGenerator()

        ai_text = generator.generate(
            build_ai_prompt(retrieved_context)
        )

    if ai_text:
        all_safe_sources = list(
            dict.fromkeys(
                item.source_id
                for item in progress_items
            )
        )

        candidates.append(
            CandidateContextItem(
                candidate_id=f"candidate-{uuid4().hex[:8]}",
                game_entry_id=game.game_entry_id,
                category="where_left_off",
                candidate_value=ai_text,
                source_references=all_safe_sources,
                support_type="AI Inferred",
                status="Unreviewed",
            )
        )

    return candidates