
class InteractionController:

    def __init__(self):
        self.previous_pinch = False
        self.previous_gesture = "SIN GESTO"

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

        # Detectar un swipe.
        if swipe:
            events.append(f"SWIPE_{swipe}")

        self.previous_pinch = is_pinching
        self.previous_gesture = current_gesture

        return events

    def reset(self):
        self.previous_pinch = False
        self.previous_gesture = "SIN GESTO"
