
import cv2

from config.settings import (
    MENU_Y1,
    MENU_Y2,
    MENU_X1,
    MENU_X2,
    MENU_GAP
)


class MenuView:
    """
    Se encarga exclusivamente de dibujar el menu
    y sus opciones sobre el fotograma de la camara.
    """

    def obtener_opcion_cursor(self, cursor_x, cursor_y):
        """
        Devuelve el indice de la tarjeta situada bajo el cursor.
        Si no hay ninguna, devuelve None.
        """

        if cursor_x is None or cursor_y is None:
            return None

        if not (MENU_Y1 <= cursor_y <= MENU_Y2):
            return None

        total_width = MENU_X2 - MENU_X1
        card_width = (total_width - MENU_GAP * 3) / 4

        for i in range(4):
            x1 = int(MENU_X1 + i * (card_width + MENU_GAP))
            x2 = int(x1 + card_width)

            if x1 <= cursor_x <= x2:
                return i

        return None

    def dibujar(self, frame, menu):
        """
        Dibuja el menu principal o la pantalla de una opcion.
        """

        if menu.abierta is not None:

            cv2.rectangle(
                frame,
                (MENU_X1, MENU_Y1),
                (MENU_X2, MENU_Y2),
                (70, 70, 70),
                -1
            )

            cv2.rectangle(
                frame,
                (MENU_X1, MENU_Y1),
                (MENU_X2, MENU_Y2),
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"DENTRO DE: {menu.abierta}",
                (MENU_X1 + 25, MENU_Y1 + 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.1,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "CIERRA EL PUNO PARA VOLVER",
                (MENU_X1 + 25, MENU_Y1 + 135),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            return

        total_width = MENU_X2 - MENU_X1
        card_width = (total_width - MENU_GAP * 3) / 4

        for i, opcion in enumerate(menu.OPCIONES):

            x1 = int(MENU_X1 + i * (card_width + MENU_GAP))
            x2 = int(x1 + card_width)

            seleccionado = i == menu.indice

            if seleccionado:
                color_fondo = (90, 90, 20)
                color_borde = (0, 255, 255)
                grosor = 4
            else:
                color_fondo = (55, 55, 55)
                color_borde = (180, 180, 180)
                grosor = 2

            cv2.rectangle(
                frame,
                (x1, MENU_Y1),
                (x2, MENU_Y2),
                color_fondo,
                -1
            )

            cv2.rectangle(
                frame,
                (x1, MENU_Y1),
                (x2, MENU_Y2),
                color_borde,
                grosor
            )

            texto_size = cv2.getTextSize(
                opcion,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                2
            )[0]

            texto_x = x1 + (x2 - x1 - texto_size[0]) // 2
            texto_y = MENU_Y1 + 100

            cv2.putText(
                frame,
                opcion,
                (texto_x, texto_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

        cv2.putText(
            frame,
            "APUNTA A UNA OPCION Y HAZ PINZA",
            (MENU_X1, MENU_Y1 - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )
