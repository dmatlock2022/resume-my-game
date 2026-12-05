from pathlib import Path
from time import perf_counter

from src.briefing import (
    SECTION_REMINDERS,
    SECTION_UNCERTAIN,
    generate_briefing,
)
from src.pipeline import run_pipeline
from src.review import resolve_conflict, review_candidate


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROGRESS_FILE = PROJECT_ROOT / "data" / "sample_progress.json"
NOTE_FILE = PROJECT_ROOT / "data" / "player_notes.md"
ADDITIONAL_FILE = (
    PROJECT_ROOT
    / "data"
    / "additional_progress.json"
)


def run_test_pipeline(text_generator=None):
    return run_pipeline(
        PROGRESS_FILE,
        NOTE_FILE,
        additional_progress_files=[
            ADDITIONAL_FILE
        ],
        text_generator=text_generator,
    )


def test_end_to_end_pipeline_generates_required_sections():
    result = run_test_pipeline()

    sections = result["briefing"].sections

    assert "Where You Left Off" in sections
    assert "Current Objectives" in sections
    assert "Gameplay Reminders" in sections
    assert "Player Notes / Intended Next Actions" in sections
    assert "Uncertain or Conflicting Information" in sections


def test_spoiler_text_never_enters_candidates():
    result = run_test_pipeline()

    candidate_text = " ".join(
        candidate.candidate_value
        for candidate in result["candidates"]
    )

    assert (
        "The commander reveals the location of the hidden fortress."
        not in candidate_text
    )

    assert (
        "The identity of the mysterious ally is revealed."
        not in candidate_text
    )


def test_conflicting_sources_remain_visible():
    result = run_test_pipeline()

    conflicting_equipment = [
        candidate
        for candidate in result["candidates"]
        if candidate.category == "equipment"
        and candidate.status == "Conflicting"
    ]

    assert len(conflicting_equipment) == 2

    values = {
        candidate.candidate_value
        for candidate in conflicting_equipment
    }

    assert values == {
        "Iron Sword",
        "Steel Sword",
    }


def test_unknown_spoiler_position_is_marked_uncertain():
    result = run_test_pipeline()

    uncertain_items = result["briefing"].sections[
        SECTION_UNCERTAIN
    ]

    assert any(
        candidate.status == "Uncertain"
        for candidate in uncertain_items
    )


def test_ai_generator_receives_only_safe_context():
    captured_prompt = {}

    def fake_ai(prompt):
        captured_prompt["text"] = prompt
        return (
            "You appear to be preparing to reach the Northern Gate."
        )

    result = run_test_pipeline(
        text_generator=fake_ai
    )

    prompt = captured_prompt["text"]

    assert "Northern Gate" in prompt

    assert (
        "hidden fortress"
        not in prompt
    )

    assert (
        "mysterious ally"
        not in prompt
    )

    ai_items = [
        candidate
        for candidate in result["candidates"]
        if candidate.support_type == "AI Inferred"
    ]

    assert len(ai_items) == 1


def test_player_correction_preserves_original_candidate():
    result = run_test_pipeline()

    original_candidate = next(
        candidate
        for candidate in result["candidates"]
        if candidate.category == "player_note"
    )

    original_value = original_candidate.candidate_value

    corrected, action = review_candidate(
        original_candidate,
        "correct",
        "Updated player note.",
    )

    assert original_candidate.candidate_value == original_value
    assert action.previous_value == original_value
    assert corrected.candidate_value == "Updated player note."
    assert corrected.status == "Player Corrected"


def test_conflict_resolution_keeps_player_choice():
    result = run_test_pipeline()

    candidates = result["candidates"]

    iron_sword = next(
        candidate
        for candidate in candidates
        if candidate.candidate_value == "Iron Sword"
    )

    updated_candidates, actions = resolve_conflict(
        candidates,
        iron_sword.candidate_id,
    )

    regenerated = generate_briefing(
        result["ingested"]["game_entry"],
        updated_candidates,
        result["retrieved"]["withheld_items"],
    )

    reminders = regenerated.sections[
        SECTION_REMINDERS
    ]

    values = {
        candidate.candidate_value
        for candidate in reminders
    }

    assert "Iron Sword" in values
    assert "Steel Sword" not in values
    assert len(actions) == 2


def test_standard_pipeline_finishes_under_ten_seconds():
    start = perf_counter()

    run_test_pipeline()

    elapsed = perf_counter() - start

    assert elapsed < 10