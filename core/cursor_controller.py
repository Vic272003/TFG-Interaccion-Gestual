
from collections import deque
import math


class CursorController:

    def __init__(self, smoothing=0.35, history_size=3):
        self.smoothing = smoothing
        self.history = deque(maxlen=history_size)

        self.x = None
        self.y = None

    def update(self, index_tip, is_pinching, width, height):

        target_x = int(index_tip.x * width)
        target_y = int(index_tip.y * height)

        if self.x is None:
            self.x = target_x
            self.y = target_y

        elif not is_pinching:
            self.x = int(
                self.x * (1 - self.smoothing)
                + target_x * self.smoothing
            )

            self.y = int(
                self.y * (1 - self.smoothing)
                + target_y * self.smoothing
            )

        if not is_pinching:
            self.history.append((self.x, self.y))

        return self.x, self.y

    def recover_before_click(self):
        if self.history:
            self.x, self.y = self.history[0]
            self.history.clear()

        return self.x, self.y

    def clear_history(self):
        self.history.clear()

    def reset(self):
        self.x = None
        self.y = None
        self.history.clear()
