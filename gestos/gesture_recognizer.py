
import math


class GestureRecognizer:
    """
    Reconoce gestos a partir de los landmarks proporcionados
    por MediaPipe.

    Inicialmente utiliza reglas geometricas.
    Mas adelante podremos incorporar un clasificador propio.
    """

    def __init__(self, thumb_threshold=0.55):
        self.thumb_threshold = thumb_threshold

    @staticmethod
    def is_finger_extended(landmarks, tip_id, pip_id):
        return landmarks[tip_id].y < landmarks[pip_id].y

    def is_thumb_extended(self, landmarks):
        palm_size = math.dist(
            (landmarks[0].x, landmarks[0].y),
            (landmarks[9].x, landmarks[9].y)
        )

        if palm_size <= 0:
            return False

        thumb = (landmarks[4].x, landmarks[4].y)

        closest = min(
            math.dist(
                thumb,
                (landmarks[i].x, landmarks[i].y)
            )
            for i in (5, 6, 9, 10)
        )

        return closest / palm_size > self.thumb_threshold

    def recognize(self, landmarks, is_pinching):
        """
        Devuelve:
        PINZA, MANO ABIERTA, PUÑO CERRADO o SEGUIMIENTO.
        """

        if is_pinching:
            return "PINZA"

        finger_states = [
            self.is_finger_extended(landmarks, 8, 6),
            self.is_finger_extended(landmarks, 12, 10),
            self.is_finger_extended(landmarks, 16, 14),
            self.is_finger_extended(landmarks, 20, 18)
        ]

        extended_fingers = sum(finger_states)

        if extended_fingers == 4:
            return "MANO ABIERTA"

        if (
            extended_fingers == 0
            and self.is_thumb_extended(landmarks)
        ):
            return "PUÑO CERRADO"

        if finger_states == [True, True, False, False]:
            return "DOS DEDOS"
    
        return "SEGUIMIENTO"
