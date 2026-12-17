
class GestureStabilizer:

    def __init__(self, stable_frames=5):
        self.stable_frames = stable_frames
        self.current_gesture = "SIN GESTO"
        self.candidate_gesture = None
        self.candidate_frames = 0

    def update(self, detected_gesture):
        """
        Solo cambia el gesto actual cuando la nueva detección
        se mantiene durante varios fotogramas consecutivos.
        """

        if detected_gesture == self.current_gesture:
            self.candidate_gesture = None
            self.candidate_frames = 0
            return self.current_gesture

        if detected_gesture == self.candidate_gesture:
            self.candidate_frames += 1
        else:
            self.candidate_gesture = detected_gesture
            self.candidate_frames = 1

        if self.candidate_frames >= self.stable_frames:
            self.current_gesture = detected_gesture
            self.candidate_gesture = None
            self.candidate_frames = 0

        return self.current_gesture

    def reset(self):
        self.current_gesture = "SIN GESTO"
        self.candidate_gesture = None
        self.candidate_frames = 0

        return self.current_gesture
