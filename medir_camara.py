import time
import cv2
from config.settings import DEFAULT_CAMERA_INDEX

for formato in (None, "MJPG", "YUY2"):
    for ancho, alto in ((640, 480), (800, 600), (1280, 720)):
        cap = cv2.VideoCapture(DEFAULT_CAMERA_INDEX, cv2.CAP_DSHOW)
        if formato:
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*formato))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, ancho)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, alto)

        for _ in range(10):      # dejar que la cámara se estabilice
            cap.read()

        inicio = time.perf_counter()
        leidos = sum(cap.read()[0] for _ in range(60))
        fps = leidos / (time.perf_counter() - inicio)

        real = (int(cap.get(3)), int(cap.get(4)))
        print(f"{formato or 'defecto'} pedido {ancho}x{alto} "
              f"-> real {real}: {fps:.1f} FPS")
        cap.release()