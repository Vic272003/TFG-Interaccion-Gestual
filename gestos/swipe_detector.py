
import time
from collections import deque

from config.settings import (
    SWIPE_DISTANCE,
    SWIPE_TIME,
    REARM_TIME,
    REARM_CENTER,
    REARM_STILL,
    SWIPE_COOLDOWN,
    SWIPE_LOST_FRAMES
)


class SwipeDetector:

    def __init__(self):
        # Posiciones recientes: (tiempo, x, y).
        self.points = deque()
        self.lost = 0
        self.last_swipe = 0.0
        self.armed = True
        self.rest_x = 0.0
        self.rest_start = 0.0

    def clear_points(self):
        self.points.clear()

    def detect(self, landmarks, detected_gesture):
        """
        Devuelve "DERECHA", "IZQUIERDA" o None.
        Sigue la base del dedo corazón, que es más estable
        que las puntas de los dedos.
        """
        now = time.monotonic()

        if now - self.last_swipe < SWIPE_COOLDOWN:
            return None

        if detected_gesture != "MANO ABIERTA":
            self.lost += 1

            if self.lost > SWIPE_LOST_FRAMES:
                self.points.clear()

            return None

        self.lost = 0
        x, y = landmarks[9].x, landmarks[9].y

        # Tras un swipe, esperar a que la mano repose en el centro.
        if not self.armed:
            if abs(x - self.rest_x) > REARM_STILL:
                self.rest_x = x
                self.rest_start = now

            elif (
                now - self.rest_start >= REARM_TIME
                and abs(x - 0.5) < REARM_CENTER
            ):
                self.armed = True

            return None

        self.points.append((now, x, y))

        # Descartar posiciones demasiado antiguas.
        while now - self.points[0][0] > SWIPE_TIME:
            self.points.popleft()

        dx = x - self.points[0][1]
        dy = y - self.points[0][2]

        # Movimiento largo y principalmente horizontal.
        if abs(dx) < SWIPE_DISTANCE or abs(dy) > abs(dx) * 0.5:
            return None

        self.points.clear()
        self.last_swipe = now
        self.armed = False
        self.rest_x = x
        self.rest_start = now

        return "DERECHA" if dx > 0 else "IZQUIERDA"
