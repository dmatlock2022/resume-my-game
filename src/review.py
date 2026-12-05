from dataclasses import replace
from datetime import datetime
from typing import List, Optional, Tuple
from uuid import uuid4

from src.models import (
    CandidateContextItem,
    ReviewAction,
)


def review_candidate(
    candidate: CandidateContextItem,
    action: str,
    reviewed_value: Optional[str] = None,
) -> Tuple[CandidateContextItem, ReviewAction]:
    """
    Accept, correct, or reject a candidate without changing
    the original candidate object.
    """

    action = action.lower()

    if action not in {"accept", "correct", "reject"}:
        raise ValueError(
            "Review action must be accept, correct, or reject"
        )

    previous_value = candidate.candidate_value

    updated_candidate = replace(candidate)

    if action == "accept":
        updated_candidate.status = "Player Confirmed"

    elif action == "correct":
        if not reviewed_value:
            raise ValueError(
                "A corrected value is required"
            )

        updated_candidate.candidate_value = reviewed_value
        updated_candidate.support_type = "Player Corrected"
        updated_candidate.status = "Player Corrected"

    elif action == "reject":
        updated_candidate.status = "Rejected"

    review_action = ReviewAction(
        review_action_id=f"review-{uuid4().hex[:8]}",
        related_item_id=candidate.candidate_id,
        action=action,
        previous_value=previous_value,
        reviewed_value=reviewed_value,
        timestamp=datetime.now().isoformat(),
    )

    return updated_candidate, review_action


def resolve_conflict(
    candidates: List[CandidateContextItem],
    chosen_candidate_id: str,
) -> Tuple[List[CandidateContextItem], List[ReviewAction]]:
    """Resolve one conflict by confirming one value and rejecting the others."""

    chosen = next(
        (
            candidate
            for candidate in candidates
            if candidate.candidate_id == chosen_candidate_id
        ),
        None,
    )

    if chosen is None:
        raise ValueError("Chosen candidate was not found")

    if chosen.status != "Conflicting":
        raise ValueError(
            "Chosen candidate is not part of a conflict"
        )

    updated_candidates = []
    review_actions = []

    for candidate in candidates:
        if (
            candidate.category == chosen.category
            and candidate.status == "Conflicting"
        ):
            action = (
                "accept"
                if candidate.candidate_id == chosen_candidate_id
                else "reject"
            )

            updated, review = review_candidate(
                candidate,
                action,
            )

            updated_candidates.append(updated)
            review_actions.append(review)

        else:
            updated_candidates.append(candidate)

    return updated_candidates, review_actions