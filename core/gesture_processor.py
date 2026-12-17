
from config.settings import (
    PINCH_THRESHOLD,
    THUMB_THRESHOLD,
    GESTURE_STABLE_FRAMES
)

from gestos.pinch_detector import PinchDetector
from gestos.gesture_recognizer import GestureRecognizer
from gestos.gesture_stabilizer import GestureStabilizer
from gestos.swipe_detector import SwipeDetector
from core.interaction_controller import InteractionController


class GestureProcessor:

    def __init__(self):
        self.pinch_detector = PinchDetector(
            threshold=PINCH_THRESHOLD
        )

        self.gesture_recognizer = GestureRecognizer(
            thumb_threshold=THUMB_THRESHOLD
        )

        self.gesture_stabilizer = GestureStabilizer(
            stable_frames=GESTURE_STABLE_FRAMES
        )

        self.swipe_detector = SwipeDetector()
        self.interaction_controller = InteractionController()

    @property
    def current_gesture(self):
        return self.gesture_stabilizer.current_gesture

    @property
    def previous_pinch(self):
        return self.interaction_controller.previous_pinch

    @property
    def swipe_armed(self):
        return self.swipe_detector.armed

    def process(self, landmarks):

        is_pinching = self.pinch_detector.detect(landmarks)

        detected_gesture = self.gesture_recognizer.recognize(
            landmarks,
            is_pinching
        )

        current_gesture = self.gesture_stabilizer.update(
            detected_gesture
        )

        swipe = self.swipe_detector.detect(
            landmarks,
            detected_gesture
        )

        events = self.interaction_controller.update(
            is_pinching,
            current_gesture,
            swipe
        )

        return is_pinching, current_gesture, events

    def reset(self):
        self.gesture_stabilizer.reset()
        self.swipe_detector.clear_points()
        self.interaction_controller.reset()
