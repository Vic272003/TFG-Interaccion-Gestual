
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from config.settings import (
    MENU_Y1,
    MENU_Y2,
    MENU_X1,
    MENU_X2,
    MENU_GAP
)

def fuente(nombre, tam):
    try:
        return ImageFont.truetype(f"C:/Windows/Fonts/{nombre}", tam)
    except OSError:
        return ImageFont.load_default(tam)


GRANDE = fuente("segoeuil.ttf", 40)
MEDIA = fuente("segoeuil.ttf", 24)
PEQUENA = fuente("segoeui.ttf", 16)
NOMBRES = {"Television": "Televisión", "Musica": "Música"}
NEGRITA = fuente("seguisb.ttf", 21)
FONDO = (24, 32, 52, 235)
COLORES = {
    "Television": (64, 156, 255),
    "Musica": (190, 110, 255),
    "Luces": (255, 190, 30),
    "Tiempo": (30, 205, 165),
}


def icono(d, opcion, x, y, c):
    if opcion == "Television":
        d.rounded_rectangle((x-24, y-18, x+24, y+12), radius=5, outline=c, width=4)
        d.line((x-12, y+21, x+12, y+21), fill=c, width=4)
    elif opcion == "Musica":
        d.ellipse((x-19, y+8, x-5, y+20), fill=c)
        d.ellipse((x+7, y+3, x+21, y+15), fill=c)
        d.line((x-7, y+14, x-7, y-15, x+19, y-21, x+19, y+9), fill=c, width=4)
    elif opcion == "Luces":
        d.ellipse((x-16, y-24, x+16, y+8), outline=c, width=4)
        for dy in (13, 20):
            d.line((x-8, y+dy, x+8, y+dy), fill=c, width=4)
    else:  # Tiempo: un sol
        d.ellipse((x-11, y-11, x+11, y+11), fill=c)
        for dx, dy in ((1,0), (-1,0), (0,1), (0,-1),
                       (.7,.7), (-.7,.7), (.7,-.7), (-.7,-.7)):
            d.line((x+dx*16, y+dy*16, x+dx*24, y+dy*24), fill=c, width=4)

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
        base = Image.fromarray(
            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        ).convert("RGBA")
        capa = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        blanco = (255, 255, 255, 255)
        oscuro = (15, 23, 42, 255)

        if menu.abierta is not None:
            color = COLORES[menu.abierta]
            x = (MENU_X1 + MENU_X2) // 2
            d.rounded_rectangle((MENU_X1, MENU_Y1, MENU_X2, MENU_Y2),
                                radius=24, fill=FONDO, outline=color, width=3)
            icono(d, menu.abierta, x, MENU_Y1 + 40, color)
            d.text((x, MENU_Y1 + 95), NOMBRES.get(menu.abierta, menu.abierta),
                font=GRANDE, fill=blanco, anchor="mm")

            if menu.abierta == "Luces" and hasattr(menu, "luces"):
                estado = "Encendidas" if menu.luces else "Apagadas"
                d.text((x, MENU_Y1 + 130), estado,
                    font=MEDIA, fill=color, anchor="mm")
            if menu.abierta == "Tiempo":
                d.text((x, MENU_Y1 + 130), getattr(menu, "tiempo", ""),
                    font=MEDIA, fill=color, anchor="mm")
            d.text((x, MENU_Y2 - 20), "Cierra el puño para volver",
                font=PEQUENA, fill=blanco, anchor="mm")
        else:
            ancho = (MENU_X2 - MENU_X1 - MENU_GAP * 3) / 4

            for i, opcion in enumerate(menu.OPCIONES):
                x1 = int(MENU_X1 + i * (ancho + MENU_GAP))
                x2 = int(x1 + ancho)
                x = (x1 + x2) // 2
                color = COLORES[opcion]
                activa = i == menu.indice

                d.rounded_rectangle(
                    (x1, MENU_Y1, x2, MENU_Y2), radius=24,
                    fill=color if activa else FONDO,
                    outline=blanco if activa else color,
                    width=4 if activa else 2
                )
                icono(d, opcion, x, MENU_Y1 + 70, oscuro if activa else color)
                d.text((x, MENU_Y1 + 135), NOMBRES.get(opcion, opcion),
                       font=NEGRITA, fill=oscuro if activa else blanco,
                       anchor="mm")

        final = Image.alpha_composite(base, capa).convert("RGB")
        frame[:] = cv2.cvtColor(np.array(final), cv2.COLOR_RGB2BGR)
