import cv2
import math
import time
import tkinter as tk

from vision.hand_tracker import HandTracker
from interfaz.menu_view import MenuView
from core.cursor_controller import CursorController

from vision.camera_manager import CameraManager
from interfaz.video_view import VideoView
from core.gesture_processor import GestureProcessor
from interfaz.overlay_view import dibujar_cursor, dibujar_avisos, texto, dibujar_reloj
from core.weather_service import WeatherService

from tkinter import ttk
from core.menu_controller import MenuController


from config.settings import (
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    MAX_CAMERAS_TO_CHECK,
    SMOOTHING,
    CURSOR_HISTORY,
    MENU_Y1,
    MENU_Y2,
    MENU_X1,
    MENU_X2,
    MENU_GAP,
    DEFAULT_CAMERA_INDEX,
    CAPTURE_WIDTH,
    CAPTURE_HEIGHT,
    MODO_DEPURACION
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
        self.tarjeta_anterior = None
        self.camera_manager = CameraManager(
            width=CAPTURE_WIDTH,
            height=CAPTURE_HEIGHT
        )

        self.camera_indices = {}

        self.cursor_controller = CursorController(
            smoothing=SMOOTHING,
            history_size=CURSOR_HISTORY
        )
        self.cursor_x = None
        self.cursor_y = None

        self.menu = MenuController()
        self.weather = WeatherService()
        self.menu_view = MenuView()
        self.hand_tracker = HandTracker()
        
        self.gesture_processor = GestureProcessor()

        self.swipe_text = ""
        self.swipe_feedback = 0

        self.click_count = 0
        self.click_feedback = 0

        self.tiempo_anterior = None
        self.fps = 0.0
        
        # Variables para estabilizar el reconocimiento de gestos.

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
        self.video_view = VideoView(self.video_label)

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

        if not MODO_DEPURACION:
            self.modo_espejo()

    def modo_espejo(self):
        # Ocultar todo menos el vídeo (los widgets siguen existiendo)
        for widget in self.root.pack_slaves():
            if widget is not self.video_label:
                widget.pack_forget()

        self.root.configure(bg="black")
        self.video_label.configure(background="black", anchor="center")
        self.video_label.pack_configure(expand=True, fill="both", pady=0)

        self.root.resizable(True, True)
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.close_application())
        self.video_view.ampliar = True

    # ==================================================
    # DETECCION DE CAMARAS
    # ==================================================


    
    def refresh_cameras(self):

        self.status_label.config(
            text="Buscando camaras disponibles..."
        )

        self.camera_manager.release()

        self.camera_selector.set("")
        self.camera_selector["values"] = []

        self.camera_indices = self.camera_manager.find_cameras(
            MAX_CAMERAS_TO_CHECK
        )

        available_cameras = list(self.camera_indices.keys())

        self.camera_selector["values"] = available_cameras

        if available_cameras:

            indices = list(self.camera_indices.values())
            posicion = (indices.index(DEFAULT_CAMERA_INDEX)
                        if DEFAULT_CAMERA_INDEX in indices else 0)
            self.camera_selector.current(posicion)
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

        opened = self.camera_manager.select_camera(index)

        self.cursor_controller.reset()
        self.gesture_processor.reset()
        self.cursor_x = None
        self.cursor_y = None

        if not opened:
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


    
    # ==================================================
    # PROCESAMIENTO DE VIDEO
    # ==================================================

    def update_frame(self):

        if not self.running:
            return

        if self.camera_manager.is_open():
            success, frame = self.camera_manager.read()

            if success:
                ahora = time.perf_counter()
                if self.tiempo_anterior is not None:
                    actual = 1 / (ahora - self.tiempo_anterior)
                    # Media suavizada para que el número no baile
                    self.fps = actual if self.fps == 0 else 0.9 * self.fps + 0.1 * actual
                self.tiempo_anterior = ahora
                frame = cv2.flip(frame, 1)

                frame = cv2.resize(
                    frame,
                    (CAMERA_WIDTH, CAMERA_HEIGHT)
                )

                results = self.hand_tracker.detect(frame)

                if results.multi_hand_landmarks:

                    hand = results.multi_hand_landmarks[0]

                    if MODO_DEPURACION:
                        self.hand_tracker.draw_landmarks(
                            frame,
                            hand
                        )

                    landmarks = hand.landmark

                    
                    index_tip = landmarks[8]

                    # ----------------------------------
                    # PROCESAMIENTO DE GESTOS
                    # ----------------------------------

                    is_pinching, current_gesture, events = (
                        self.gesture_processor.process(landmarks)
                    )

                    # ----------------------------------
                    # MOVIMIENTO DEL CURSOR
                    # ----------------------------------

                    self.cursor_x, self.cursor_y = self.cursor_controller.update(
                        index_tip,
                        is_pinching,
                        CAMERA_WIDTH,
                        CAMERA_HEIGHT
                    )

                    # El puntero solo selecciona al entrar en otra tarjeta
                    # y cuando no se está usando la mano abierta (swipe).
                    opcion = self.menu_view.obtener_opcion_cursor(
                        self.cursor_x,
                        self.cursor_y
                    )

                    if (
                        opcion is not None
                        and opcion != self.tarjeta_anterior
                        and current_gesture != "MANO ABIERTA"
                    ):
                        self.menu.seleccionar(opcion)

                    self.tarjeta_anterior = opcion

                    # ----------------------------------
                    # EJECUTAR EVENTOS
                    # ----------------------------------

                    for event in events:

                        if event == "CLIC":
                            self.cursor_x, self.cursor_y = (
                                self.cursor_controller.recover_before_click()
                            )

                            self.click_count += 1
                            self.click_feedback = 15

                        elif event == "SWIPE_IZQUIERDA" or event == "SWIPE_DERECHA":
                            self.swipe_text = event.replace("_", " ")
                            self.swipe_feedback = 25

                        self.menu.ejecutar(event)

                    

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
                        self.gesture_processor.current_gesture,
                        (255, 255, 255)
                    )

                    if MODO_DEPURACION:
                        cv2.putText(
                            frame,
                            self.gesture_processor.current_gesture.replace("Ñ", "N"),
                            (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.9,
                            gesture_color,
                            2
                        )

                else:
                    self.gesture_processor.reset()
                    self.cursor_controller.clear_history()

                    self.cursor_x = None
                    self.cursor_y = None

                    if MODO_DEPURACION:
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

                

                if self.menu.visible:
                    self.menu.tiempo = self.weather.texto
                    self.menu_view.dibujar(frame, self.menu)

                    if self.cursor_x is not None:
                        dibujar_cursor(frame, self.cursor_x, self.cursor_y,
                                    self.gesture_processor.previous_pinch)


                if MODO_DEPURACION:
                    dibujar_avisos(
                        frame,
                        self.click_count,
                        self.click_feedback > 0,
                        self.gesture_processor.swipe_armed,
                        self.swipe_text if self.swipe_feedback > 0 else ""
                    )

                self.click_feedback = max(0, self.click_feedback - 1)
                self.swipe_feedback = max(0, self.swipe_feedback - 1)

                if MODO_DEPURACION:
                    texto(frame, f"FPS: {self.fps:.1f}", (CAMERA_WIDTH - 170, CAMERA_HEIGHT - 25), 0.7, (255, 255, 255))
                # ----------------------------------
                # MOSTRAR EN TKINTER
                # ----------------------------------
                dibujar_reloj(frame)
                self.video_view.show(frame)

                self.gesture_label.config(
                    text=f"Gesto: {self.gesture_processor.current_gesture}"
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

        self.camera_manager.release()

        self.hand_tracker.close()
        self.root.destroy()


# ==================================================
# INICIO
# ==================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = GestureApplication(root)

    root.mainloop()
