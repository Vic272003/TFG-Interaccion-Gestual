
import math

from config.settings import PINCH_THRESHOLD


class PinchDetector:

    def __init__(self, threshold=PINCH_THRESHOLD):
        self.threshold = threshold

    def detect(self, landmarks):

        wrist = landmarks[0]
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_mcp = landmarks[9]

        pinch_distance = math.dist(
            (thumb_tip.x, thumb_tip.y),
            (index_tip.x, index_tip.y)
        )

        palm_size = math.dist(
            (wrist.x, wrist.y),
            (middle_mcp.x, middle_mcp.y)
        )

        normalized_distance = (
            pinch_distance / palm_size
            if palm_size > 0 else 999
        )

        return normalized_distance < self.threshold
