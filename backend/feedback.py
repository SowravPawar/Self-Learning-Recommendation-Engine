# backend/feedback.py

from .storage import Storage
from .models import Feedback
from .config import FEEDBACK_LEARNING_RATE


class FeedbackEngine:
    def __init__(self, storage: Storage):
        self.storage = storage

    def apply_feedback(self, fb: Feedback):
        """
        Very simple 'RL-like' update:
        - Positive reward increases bias for that item.
        - Negative reward decreases bias.
        """
        delta = FEEDBACK_LEARNING_RATE * fb.reward
        self.storage.update_user_item_bias(fb.user_id, fb.item_id, delta)
