import time
from config.settings import MENU_HOLD_TIME

class InteractionController:

    def __init__(self):
        self.previous_pinch = False
        self.previous_gesture = "SIN GESTO"
        self.hold_start = None
        self.hold_done = False

    def update(self, is_pinching, current_gesture, swipe=None):

        events = []

        # Detectar el inicio de una pinza.
        if is_pinching and not self.previous_pinch:
            events.append("CLIC")

        # Detectar la formación de un puño.
        if (
            current_gesture == "PUÑO CERRADO"
            and self.previous_gesture != "PUÑO CERRADO"
        ):
            events.append("VOLVER")

        # Detectar la formación de dos dedos.
        if current_gesture == "DOS DEDOS":
            if self.hold_start is None:
                self.hold_start = time.monotonic()
            elif (not self.hold_done
                and time.monotonic() - self.hold_start >= MENU_HOLD_TIME):
                events.append("MENU")
                self.hold_done = True   # una sola vez por gesto
        else:
            self.hold_start = None
            self.hold_done = False
        # Detectar un swipe.
        if swipe:
            events.append(f"SWIPE_{swipe}")

        self.previous_pinch = is_pinching
        self.previous_gesture = current_gesture

        return events

    def reset(self):
        self.previous_pinch = False
        self.previous_gesture = "SIN GESTO"
        self.hold_start = None
        self.hold_done = False
