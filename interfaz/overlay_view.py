import cv2


def dibujar_cursor(frame, x, y, pulsando):
    color = (0, 0, 255) if pulsando else (0, 255, 0)
    cv2.circle(frame, (x, y), 15, color, -1)
    cv2.circle(frame, (x, y), 22, (255, 255, 255), 2)