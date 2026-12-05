from collections import defaultdict
from typing import List, Set

from src.models import ProgressItem


SINGLE_VALUE_CATEGORIES = {
    "equipment",
}


def find_conflicting_item_ids(
    progress_items: List[ProgressItem],
) -> Set[str]:
    """
    Find conflicting values for categories that should have
    one current value in this prototype.
    """

    grouped_items = defaultdict(list)

    for item in progress_items:
        if item.category in SINGLE_VALUE_CATEGORIES:
            grouped_items[item.category].append(item)

    conflict_ids = set()

    for items in grouped_items.values():
        values = {
            item.value.strip().lower()
            for item in items
        }

        sources = {
            item.source_id
            for item in items
        }

        if len(values) > 1 and len(sources) > 1:
            for item in items:
                conflict_ids.add(item.item_id)

    return conflict_ids