import math
import random

from player import Tank
from settings import BOT_PATROL_INITIAL_TIME_RANGE


class Enemy(Tank):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ai_state = {
            "mode": "patrol",
            "turn": random.uniform(-math.pi, math.pi),
            "timer": random.uniform(*BOT_PATROL_INITIAL_TIME_RANGE),
        }
