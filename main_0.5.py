import cv2
import mediapipe as mp
import math
import time
import tkinter as tk

from collections import deque
from tkinter import ttk
from PIL import Image, ImageTk


# ==================================================
# CONFIGURACION
# ==================================================

CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540

PINCH_THRESHOLD = 0.32
SMOOTHING = 0.35

MAX_CAMERAS_TO_CHECK = 10

# Numero de fotogramas consecutivos necesarios para confirmar
# un cambio de gesto. Evita cambios por detecciones puntuales.
GESTURE_STABLE_FRAMES = 5

# Separacion minima (relativa al tamaño de la palma) entre la punta
# del pulgar y la base de los dedos para considerarlo extendido.
THUMB_THRESHOLD = 0.55

# Al hacer clic, el cursor vuelve a la posicion que tenia este
# numero de fotogramas antes, cuando aun no se habia cerrado la pinza.
CURSOR_HISTORY = 6

# Swipe: desplazamiento lateral rapido con la mano abierta.
SWIPE_DISTANCE = 0.18     # Fraccion del ancho de la imagen
SWIPE_TIME = 0.7          # Segundos maximos para recorrerla
SWIPE_COOLDOWN = 1.0      # Evita que la vuelta de la mano cuente
SWIPE_LOST_FRAMES = 6     # Fallos seguidos tolerados (imagen movida)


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
        self.root.geometry("1020x720")
        self.root.resizable(False, False)

        self.cap = None
        self.camera_indices = {}

        self.cursor_x = None
        self.cursor_y = None
        self.cursor_history = deque(maxlen=CURSOR_HISTORY)

        # Posiciones recientes de la mano abierta: (tiempo, x, y).
        self.swipe_points = deque()
        self.swipe_lost = 0
        self.swipe_last = 0.0
        self.swipe_text = ""
        self.swipe_feedback = 0

        self.previous_pinch = False
        self.click_count = 0
        self.click_feedback = 0

        # Variables para estabilizar el reconocimiento de gestos.
        self.current_gesture = "SIN GESTO"
        self.candidate_gesture = None
        self.candidate_frames = 0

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
        self.status_label.pack(pady=4)

        self.gesture_label = ttk.Label(
            self.root,
            text="Gesto: SIN GESTO",
            font=("Arial", 13, "bold")
        )
        self.gesture_label.pack(pady=4)

        self.click_label = ttk.Label(
            self.root,
            text="Clics: 0",
            font=("Arial", 12, "bold")
        )
        self.click_label.pack(pady=4)

        instructions = ttk.Label(
            self.root,
            text=(
                "Mueve el indice para controlar el cursor. "
                "Junta pulgar e indice para hacer clic. "
                "Desliza la mano abierta a los lados para hacer swipe."
            ),
            font=("Arial", 10)
        )
        instructions.pack(pady=8)

    # ==================================================
    # DETECCION DE CAMARAS
    # ==================================================

    def open_camera(self, index):

        # Probar primero DirectShow y despues Media Foundation.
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

                # Comprobar que realmente entrega imagen.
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

        # Liberar la camara actual antes de escanear dispositivos.
        if self.cap is not None:
            self.cap.release()
            self.cap = None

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
                text=(
                    "Se han encontrado "
                    f"{len(available_cameras)} camaras."
                )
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
        self.cursor_history.clear()
        self.swipe_points.clear()
        self.previous_pinch = False
        self.reset_gesture_state()

        if self.cap is None:
            self.status_label.config(
                text=f"No se pudo abrir la camara {index}."
            )
        else:
            self.status_label.config(
                text=f"Utilizando {selected}"
            )

    # ==================================================
    # RECONOCIMIENTO DE GESTOS
    # ==================================================

    @staticmethod
    def is_finger_extended(landmarks, tip_id, pip_id):
        """
        Para los cuatro dedos (indice, corazon, anular y meñique),
        la punta debe estar por encima de la articulacion intermedia
        en la imagen. MediaPipe utiliza coordenadas con el eje Y
        creciendo hacia abajo.
        """
        return landmarks[tip_id].y < landmarks[pip_id].y

    @staticmethod
    def is_thumb_extended(landmarks):
        """
        El pulgar esta extendido si su punta queda separada de la
        base y la articulacion intermedia del indice y del corazon.
        """
        palm_size = math.dist(
            (landmarks[0].x, landmarks[0].y),
            (landmarks[9].x, landmarks[9].y)
        )

        if palm_size <= 0:
            return False

        thumb = (landmarks[4].x, landmarks[4].y)

        closest = min(
            math.dist(thumb, (landmarks[i].x, landmarks[i].y))
            for i in (5, 6, 9, 10)
        )

        return closest / palm_size > THUMB_THRESHOLD

    def recognize_gesture(self, landmarks, is_pinching):
        """
        Reconocimiento inicial basado en reglas:
        - PINZA: pulgar e indice suficientemente cerca.
        - MANO ABIERTA: los cuatro dedos principales extendidos.
        - PUÑO CERRADO: esos cuatro dedos recogidos y el pulgar fuera.
        - SEGUIMIENTO: cualquier otra configuracion.
        """

        if is_pinching:
            return "PINZA"

        finger_states = [
            self.is_finger_extended(landmarks, 8, 6),    # Indice
            self.is_finger_extended(landmarks, 12, 10),  # Corazon
            self.is_finger_extended(landmarks, 16, 14),  # Anular
            self.is_finger_extended(landmarks, 20, 18)   # Meñique
        ]

        extended_fingers = sum(finger_states)

        if extended_fingers == 4:
            return "MANO ABIERTA"

        if extended_fingers == 0 and self.is_thumb_extended(landmarks):
            return "PUÑO CERRADO"

        return "SEGUIMIENTO"

    def detect_swipe(self, landmarks, detected_gesture):
        """
        Devuelve "DERECHA", "IZQUIERDA" o None. Sigue la base del
        dedo corazon, que es mas estable que las puntas.
        """
        now = time.monotonic()

        if now - self.swipe_last < SWIPE_COOLDOWN:
            return None

        if detected_gesture != "MANO ABIERTA":
            self.swipe_lost += 1
            if self.swipe_lost > SWIPE_LOST_FRAMES:
                self.swipe_points.clear()
            return None

        self.swipe_lost = 0
        x, y = landmarks[9].x, landmarks[9].y
        self.swipe_points.append((now, x, y))

        # Descartar las posiciones demasiado antiguas.
        while now - self.swipe_points[0][0] > SWIPE_TIME:
            self.swipe_points.popleft()

        dx = x - self.swipe_points[0][1]
        dy = y - self.swipe_points[0][2]

        # Debe ser un movimiento largo y principalmente horizontal.
        if abs(dx) < SWIPE_DISTANCE or abs(dy) > abs(dx) * 0.5:
            return None

        self.swipe_points.clear()
        self.swipe_last = now

        return "DERECHA" if dx > 0 else "IZQUIERDA"

    def update_gesture_state(self, detected_gesture):
        """
        Solo cambia el gesto mostrado cuando la nueva deteccion
        se mantiene durante varios fotogramas consecutivos.
        """

        if detected_gesture == self.current_gesture:
            self.candidate_gesture = None
            self.candidate_frames = 0
            return

        if detected_gesture == self.candidate_gesture:
            self.candidate_frames += 1
        else:
            self.candidate_gesture = detected_gesture
            self.candidate_frames = 1

        if self.candidate_frames >= GESTURE_STABLE_FRAMES:
            self.current_gesture = detected_gesture
            self.candidate_gesture = None
            self.candidate_frames = 0

    def reset_gesture_state(self):
        self.current_gesture = "SIN GESTO"
        self.candidate_gesture = None
        self.candidate_frames = 0
        self.gesture_label.config(text="Gesto: SIN GESTO")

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
                    elif not is_pinching:
                        self.cursor_x = int(
                            self.cursor_x * (1 - SMOOTHING)
                            + target_x * SMOOTHING
                        )

                        self.cursor_y = int(
                            self.cursor_y * (1 - SMOOTHING)
                            + target_y * SMOOTHING
                        )

                    if not is_pinching:
                        self.cursor_history.append(
                            (self.cursor_x, self.cursor_y)
                        )

                    # Contar un clic solo al iniciar la pinza.
                    if is_pinching and not self.previous_pinch:
                        # Recuperar la posicion anterior al gesto.
                        if self.cursor_history:
                            self.cursor_x, self.cursor_y = (
                                self.cursor_history[0]
                            )
                            self.cursor_history.clear()

                        self.click_count += 1
                        self.click_feedback = 15

                    self.previous_pinch = is_pinching

                    # ----------------------------------
                    # RECONOCIMIENTO DEL GESTO
                    # ----------------------------------

                    detected_gesture = self.recognize_gesture(
                        landmarks,
                        is_pinching
                    )

                    self.update_gesture_state(detected_gesture)

                    swipe = self.detect_swipe(
                        landmarks,
                        detected_gesture
                    )

                    if swipe:
                        self.swipe_text = f"SWIPE {swipe}"
                        self.swipe_feedback = 25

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

                    # ----------------------------------
                    # MOSTRAR GESTO RECONOCIDO
                    # ----------------------------------

                    gesture_colors = {
                        "PINZA": (0, 0, 255),
                        "MANO ABIERTA": (0, 255, 0),
                        "PUÑO CERRADO": (255, 150, 0),
                        "SEGUIMIENTO": (255, 255, 255),
                        "SIN GESTO": (0, 0, 255)
                    }

                    gesture_color = gesture_colors.get(
                        self.current_gesture,
                        (255, 255, 255)
                    )

                    cv2.putText(
                        frame,
                        self.current_gesture,
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.9,
                        gesture_color,
                        2
                    )

                else:
                    self.previous_pinch = False
                    self.cursor_history.clear()
                    self.reset_gesture_state()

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

                if self.swipe_feedback > 0:
                    cv2.putText(
                        frame,
                        self.swipe_text,
                        (CAMERA_WIDTH // 2 - 170, 130),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.2,
                        (0, 255, 255),
                        3
                    )

                    self.swipe_feedback -= 1

                # ----------------------------------
                # MOSTRAR EN TKINTER
                # ----------------------------------

                image = Image.fromarray(
                    cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                )

                photo = ImageTk.PhotoImage(image=image)

                self.video_label.config(image=photo)
                self.video_label.image = photo

                self.gesture_label.config(
                    text=f"Gesto: {self.current_gesture}"
                )

            else:
                self.status_label.config(
                    text="Error leyendo imagen de la camara."
                )

        self.click_label.config(
            text=f"Clics: {self.click_count}"
        )

        # Programar siguiente fotograma.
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
