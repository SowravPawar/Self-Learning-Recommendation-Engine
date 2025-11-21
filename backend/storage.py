# backend/storage.py

import pandas as pd
from typing import Dict, List
from pathlib import Path

from .models import Item, UserEvent
from collections import defaultdict


class Storage:
    def __init__(self, data_path: str = "data/items_sample.csv"):
        # base_dir = project root (one level above backend/)
        base_dir = Path(__file__).resolve().parent.parent
        self.data_path = base_dir / data_path

        # Optional: print to verify
        # print("Loading items from:", self.data_path)

        self.items_df = pd.read_csv(self.data_path)
        self.items: Dict[str, Item] = {}
        self._load_items()

        # User interaction history: user_id -> List[UserEvent]
        self.user_events: Dict[str, List[UserEvent]] = defaultdict(list)

        # A simple per-user preference vector (item_id -> score adjustment)
        self.user_item_bias: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))

    def _load_items(self):
        for _, row in self.items_df.iterrows():
            item = Item(
                item_id=str(row["item_id"]),
                title=str(row["title"]),
                description=str(row["description"]),
                category=str(row["category"]),
            )
            self.items[item.item_id] = item

    def get_all_items(self) -> Dict[str, Item]:
        return self.items

    def add_user_event(self, event: UserEvent):
        self.user_events[event.user_id].append(event)

    def get_user_events(self, user_id: str) -> List[UserEvent]:
        return self.user_events.get(user_id, [])

    def update_user_item_bias(self, user_id: str, item_id: str, delta: float):
        self.user_item_bias[user_id][item_id] += delta

    def get_user_item_bias(self, user_id: str, item_id: str) -> float:
        return self.user_item_bias[user_id].get(item_id, 0.0)
