import cv2
from datetime import datetime

DIAS = ["Lunes", "Martes", "Miercoles", "Jueves",
        "Viernes", "Sabado", "Domingo"]

def dibujar_cursor(frame, x, y, pulsando):
    color = (0, 0, 255) if pulsando else (0, 255, 0)
    cv2.circle(frame, (x, y), 15, color, -1)
    cv2.circle(frame, (x, y), 22, (255, 255, 255), 2)

def texto(frame, mensaje, posicion, escala, color, grosor=2):
    cv2.putText(frame, mensaje, posicion,
                cv2.FONT_HERSHEY_SIMPLEX, escala, color, grosor)


def dibujar_avisos(frame, clics, hay_clic, swipe_listo, swipe_texto):
    alto, ancho = frame.shape[:2]

    texto(frame, f"Clics: {clics}", (20, alto - 25), 0.7, (255, 255, 255))

    if hay_clic:
        texto(frame, "CLIC!", (ancho // 2 - 60, 80), 1.2, (0, 255, 255), 3)

    if swipe_listo:
        texto(frame, "SWIPE LISTO", (ancho - 230, 40), 0.8, (0, 255, 0))

    if swipe_texto:
        texto(frame, swipe_texto, (ancho // 2 - 170, 130), 1.2, (0, 255, 255), 3)



def dibujar_reloj(frame):
    alto, ancho = frame.shape[:2]
    ahora = datetime.now()
    hora = ahora.strftime("%H:%M")
    fecha = f"{DIAS[ahora.weekday()]} {ahora.strftime('%d/%m/%Y')}"

    for mensaje, y, escala in ((hora, alto - 50, 1.4), (fecha, alto - 18, 0.7)):
        (w, _), _ = cv2.getTextSize(mensaje, cv2.FONT_HERSHEY_SIMPLEX, escala, 2)
        x = (ancho - w) // 2
        texto(frame, mensaje, (x, y), escala, (0, 0, 0), 5)        # borde
        texto(frame, mensaje, (x, y), escala, (255, 255, 255), 2)  # letra