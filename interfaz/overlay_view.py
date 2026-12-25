import cv2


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