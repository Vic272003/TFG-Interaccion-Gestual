
import cv2
import mediapipe as mp
import math
import tkinter as tk

from tkinter import ttk, messagebox
from PIL import Image, ImageTk


# ==================================================
# CONFIGURACION
# ==================================================

CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540

PINCH_THRESHOLD = 0.32
SMOOTHING = 0.35

MAX_CAMERAS_TO_CHECK = 10


# ==================================================
# MEDIAPIPE
# ==================================================

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)


# ==================================================
# APLICACION
# ==================================================

class GestureApplication:

    def __init__(self, root):

        self.root = root
        self.root.title("TFG - Interaccion gestual")
        self.root.geometry("1020x680")
        self.root.resizable(False, False)

        self.cap = None
        self.camera_indices = {}

        self.cursor_x = None
        self.cursor_y = None

        self.previous_pinch = False
        self.click_count = 0
        self.click_feedback = 0

        self.running = True

        self.create_interface()
        self.refresh_cameras()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

        self.update_frame()

    # ==================================================
    # INTERFAZ
    # ==================================================

    def create_interface(self):

        title = ttk.Label(
            self.root,
            text="Sistema de interaccion mediante gestos",
            font=("Arial", 17, "bold")
        )
        title.pack(pady=12)

        controls = ttk.Frame(self.root)
        controls.pack(pady=8)

        ttk.Label(
            controls,
            text="Seleccionar camara:"
        ).pack(side=tk.LEFT, padx=5)

        self.camera_selector = ttk.Combobox(
            controls,
            state="readonly",
            width=25
        )

        self.camera_selector.pack(
            side=tk.LEFT,
            padx=5
        )

        self.camera_selector.bind(
            "<<ComboboxSelected>>",
            self.change_camera
        )

        refresh_button = ttk.Button(
            controls,
            text="Actualizar camaras",
            command=self.refresh_cameras
        )
        refresh_button.pack(side=tk.LEFT, padx=5)

        exit_button = ttk.Button(
            controls,
            text="Salir",
            command=self.close_application
        )
        exit_button.pack(side=tk.LEFT, padx=5)

        # Zona de video
        self.video_label = ttk.Label(self.root)
        self.video_label.pack(pady=10)

        # Informacion del sistema
        self.status_label = ttk.Label(
            self.root,
            text="Esperando camara...",
            font=("Arial", 11)
        )
        self.status_label.pack(pady=5)

        self.click_label = ttk.Label(
            self.root,
            text="Clics: 0",
            font=("Arial", 12, "bold")
        )
        self.click_label.pack(pady=5)

        instructions = ttk.Label(
            self.root,
            text="Mueve el indice para controlar el cursor. "
                 "Junta pulgar e indice para hacer clic.",
            font=("Arial", 10)
        )
        instructions.pack(pady=8)

    # ==================================================
    # DETECCION DE CAMARAS
    # ==================================================

    def open_camera(self, index):

        # Probar primero DirectShow y despues Media Foundation
        backends = [
            cv2.CAP_DSHOW,
            cv2.CAP_MSMF
        ]

        for backend in backends:

            camera = cv2.VideoCapture(index, backend)

            if camera.isOpened():

                camera.set(
                    cv2.CAP_PROP_FRAME_WIDTH,
                    CAMERA_WIDTH
                )

                camera.set(
                    cv2.CAP_PROP_FRAME_HEIGHT,
                    CAMERA_HEIGHT
                )

                # Comprobar que realmente entrega imagen
                for _ in range(3):

                    success, frame = camera.read()

                    if success and frame is not None:
                        return camera

                camera.release()

            else:
                camera.release()

        return None

    def refresh_cameras(self):

        self.status_label.config(
            text="Buscando camaras disponibles..."
        )

        self.camera_selector.set("")
        self.camera_selector["values"] = []

        self.camera_indices.clear()

        available_cameras = []

        for index in range(MAX_CAMERAS_TO_CHECK):

            camera = self.open_camera(index)

            if camera is not None:

                camera.release()

                name = f"Camara {index}"

                self.camera_indices[name] = index
                available_cameras.append(name)

        self.camera_selector["values"] = available_cameras

        if available_cameras:

            self.camera_selector.current(0)
            self.change_camera()

            self.status_label.config(
                text=f"Se han encontrado "
                     f"{len(available_cameras)} camaras."
            )

        else:

            self.status_label.config(
                text="No se han encontrado camaras."
            )

    # ==================================================
    # CAMBIAR CAMARA
    # ==================================================

    def change_camera(self, event=None):

        selected = self.camera_selector.get()

        if not selected:
            return

        index = self.camera_indices[selected]

        if self.cap is not None:
            self.cap.release()
            self.cap = None

        self.cap = self.open_camera(index)

        self.cursor_x = None
        self.cursor_y = None
        self.previous_pinch = False

        if self.cap is None:

            self.status_label.config(
                text=f"No se pudo abrir la camara {index}."
            )

        else:

            self.status_label.config(
                text=f"Utilizando {selected}"
            )

    # ==================================================
    # PROCESAMIENTO DE VIDEO
    # ==================================================

    def update_frame(self):

        if not self.running:
            return

        if self.cap is not None:

            success, frame = self.cap.read()

            if success:

                frame = cv2.flip(frame, 1)

                frame = cv2.resize(
                    frame,
                    (CAMERA_WIDTH, CAMERA_HEIGHT)
                )

                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                results = hands.process(rgb_frame)

                if results.multi_hand_landmarks:

                    hand = results.multi_hand_landmarks[0]

                    mp_drawing.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

                    landmarks = hand.landmark

                    wrist = landmarks[0]
                    thumb_tip = landmarks[4]
                    index_tip = landmarks[8]
                    middle_mcp = landmarks[9]

                    # ----------------------------------
                    # MOVIMIENTO DEL CURSOR
                    # ----------------------------------

                    target_x = int(
                        index_tip.x * CAMERA_WIDTH
                    )

                    target_y = int(
                        index_tip.y * CAMERA_HEIGHT
                    )

                    if self.cursor_x is None:

                        self.cursor_x = target_x
                        self.cursor_y = target_y

                    else:

                        self.cursor_x = int(
                            self.cursor_x * (1 - SMOOTHING)
                            + target_x * SMOOTHING
                        )

                        self.cursor_y = int(
                            self.cursor_y * (1 - SMOOTHING)
                            + target_y * SMOOTHING
                        )

                    # ----------------------------------
                    # DETECCION DE PINZA
                    # ----------------------------------

                    pinch_distance = math.dist(
                        (thumb_tip.x, thumb_tip.y),
                        (index_tip.x, index_tip.y)
                    )

                    palm_size = math.dist(
                        (wrist.x, wrist.y),
                        (middle_mcp.x, middle_mcp.y)
                    )

                    normalized_distance = (
                        pinch_distance / palm_size
                        if palm_size > 0 else 999
                    )

                    is_pinching = (
                        normalized_distance < PINCH_THRESHOLD
                    )

                    if is_pinching and not self.previous_pinch:

                        self.click_count += 1
                        self.click_feedback = 15

                    self.previous_pinch = is_pinching

                    # ----------------------------------
                    # DIBUJAR CURSOR
                    # ----------------------------------

                    cursor_color = (
                        (0, 0, 255) if is_pinching
                        else (0, 255, 0)
                    )

                    cv2.circle(
                        frame,
                        (self.cursor_x, self.cursor_y),
                        15,
                        cursor_color,
                        -1
                    )

                    cv2.circle(
                        frame,
                        (self.cursor_x, self.cursor_y),
                        22,
                        (255, 255, 255),
                        2
                    )

                    gesture_text = (
                        "PINZA DETECTADA" if is_pinching
                        else "SEGUIMIENTO ACTIVO"
                    )

                    cv2.putText(
                        frame,
                        gesture_text,
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        cursor_color,
                        2
                    )

                else:

                    self.previous_pinch = False

                    cv2.putText(
                        frame,
                        "NO SE DETECTA NINGUNA MANO",
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2
                    )

                # ----------------------------------
                # INFORMACION
                # ----------------------------------

                cv2.putText(
                    frame,
                    f"Clics: {self.click_count}",
                    (20, CAMERA_HEIGHT - 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                if self.click_feedback > 0:

                    cv2.putText(
                        frame,
                        "CLIC!",
                        (CAMERA_WIDTH // 2 - 60, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.2,
                        (0, 255, 255),
                        3
                    )

                    self.click_feedback -= 1

                # ----------------------------------
                # MOSTRAR EN TKINTER
                # ----------------------------------

                image = Image.fromarray(
                    cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                )

                photo = ImageTk.PhotoImage(image=image)

                self.video_label.config(image=photo)
                self.video_label.image = photo

            else:

                self.status_label.config(
                    text="Error leyendo imagen de la camara."
                )

        self.click_label.config(
            text=f"Clics: {self.click_count}"
        )

        # Programar siguiente fotograma
        self.root.after(15, self.update_frame)

    # ==================================================
    # CERRAR APLICACION
    # ==================================================

    def close_application(self):

        if not self.running:
            return

        self.running = False

        if self.cap is not None:
            self.cap.release()
            self.cap = None

        hands.close()

        self.root.destroy()


# ==================================================
# INICIO
# ==================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = GestureApplication(root)

    root.mainloop()
