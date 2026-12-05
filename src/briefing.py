from datetime import datetime
from typing import List
from uuid import uuid4

from src.models import (
    CandidateContextItem,
    GameEntry,
    ReentryBriefing,
)


SECTION_WHERE_LEFT_OFF = "Where You Left Off"
SECTION_OBJECTIVES = "Current Objectives"
SECTION_REMINDERS = "Gameplay Reminders"
SECTION_NOTES = "Player Notes / Intended Next Actions"
SECTION_UNCERTAIN = "Uncertain or Conflicting Information"


def choose_section(candidate: CandidateContextItem) -> str:
    """Choose the correct briefing section for a candidate."""

    if candidate.status in {"Conflicting", "Uncertain"}:
        return SECTION_UNCERTAIN

    if candidate.category == "where_left_off":
        return SECTION_WHERE_LEFT_OFF

    if candidate.category == "objective":
        return SECTION_OBJECTIVES

    if candidate.category in {"equipment", "reminder"}:
        return SECTION_REMINDERS

    if candidate.category == "player_note":
        return SECTION_NOTES

    return SECTION_UNCERTAIN


def generate_briefing(
    game_entry: GameEntry,
    candidates: List[CandidateContextItem],
    withheld_items: list,
) -> ReentryBriefing:
    """Create the standard Resume My Game briefing."""

    sections = {
        SECTION_WHERE_LEFT_OFF: [],
        SECTION_OBJECTIVES: [],
        SECTION_REMINDERS: [],
        SECTION_NOTES: [],
        SECTION_UNCERTAIN: [],
    }

    for candidate in candidates:
        if candidate.status == "Rejected":
            continue

        section = choose_section(candidate)
        sections[section].append(candidate)

    unresolved_conditions = []

    for withheld in withheld_items:
        reason = withheld["reason"]

        # Unknown-position items already appear as an Uncertain candidate,
        # so do not repeat them here.
        if reason == "unknown progress position":
            continue

        unresolved_conditions.append(
            f"A spoiler-sensitive item was withheld: {reason}."
        )

    return ReentryBriefing(
        briefing_id=f"briefing-{uuid4().hex[:8]}",
        game_entry_id=game_entry.game_entry_id,
        sections=sections,
        source_references=list(
            dict.fromkeys(
                source
                for candidate in candidates
                for source in candidate.source_references
            )
        ),
        unresolved_conditions=unresolved_conditions,
        generation_time=datetime.now().isoformat(),
    )


def format_briefing(briefing: ReentryBriefing) -> str:
    """Create readable terminal output for a briefing."""

    lines = []

    for section_name, candidates in briefing.sections.items():
        lines.append(f"\n{section_name}")
        lines.append("-" * len(section_name))

        if not candidates and (
            section_name != SECTION_UNCERTAIN
            or not briefing.unresolved_conditions
        ):
            lines.append("- No information available.")

        for candidate in candidates:
            sources = ", ".join(
                candidate.source_references
            ) or "none"

            lines.append(
                f"- {candidate.candidate_value}"
            )

            lines.append(
                f"  [{candidate.support_type} | "
                f"{candidate.status} | "
                f"Sources: {sources}]"
            )

        if section_name == SECTION_UNCERTAIN:
            for condition in briefing.unresolved_conditions:
                lines.append(
                    f"- {condition}"
                )

    return "\n".join(lines)