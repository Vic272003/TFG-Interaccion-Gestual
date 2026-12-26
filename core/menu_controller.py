
"""
Controlador del menú.
Gestiona la navegación y las acciones del sistema,
sin depender de cámaras ni de reconocimiento de gestos.
"""


class MenuController:

    OPCIONES = ["Television", "Musica", "Luces", "Tiempo"]

    def __init__(self):
        self.indice = 0
        self.abierta = None
        self.visible = False

    def seleccionar(self, indice):
        if self.visible and self.abierta is None and 0 <= indice < len(self.OPCIONES):
            self.indice = indice

    def ejecutar(self, evento):
        if evento == "MENU":
            self.visible = not self.visible
            return

        if not self.visible:
            return

        if self.abierta is not None:
            if evento == "VOLVER":
                self.abierta = None
            return

        if evento == "SWIPE_DERECHA":
            self.indice = (self.indice + 1) % len(self.OPCIONES)

        elif evento == "SWIPE_IZQUIERDA":
            self.indice = (self.indice - 1) % len(self.OPCIONES)

        elif evento == "CLIC":
            self.abierta = self.OPCIONES[self.indice]

    def texto(self):
        if self.abierta is not None:
            return f"DENTRO DE: {self.abierta} (puno para volver)"

        return f"MENU: < {self.OPCIONES[self.indice]} >"
