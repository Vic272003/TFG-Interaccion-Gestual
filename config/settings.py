
# ==================================================
# CONFIGURACION GENERAL DEL SISTEMA
# ==================================================

# Camara
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAPTURE_WIDTH = 640
CAPTURE_HEIGHT = 480
MAX_CAMERAS_TO_CHECK = 10
DEFAULT_CAMERA_INDEX = 1

# Control del cursor
PINCH_THRESHOLD = 0.32
SMOOTHING = 0.35
CURSOR_HISTORY = 3

# Reconocimiento de gestos
GESTURE_STABLE_FRAMES = 5
THUMB_THRESHOLD = 0.55

# Reconocimiento de swipe
SWIPE_DISTANCE = 0.18
SWIPE_TIME = 0.7
REARM_TIME = 0.3
REARM_CENTER = 0.2
REARM_STILL = 0.03
SWIPE_COOLDOWN = 1.0
SWIPE_LOST_FRAMES = 6

# Menu visual
MENU_Y1 = 190
MENU_Y2 = 370
MENU_X1 = 30
MENU_X2 = CAMERA_WIDTH - MENU_X1
MENU_GAP = 12

# Segundos con dos dedos para mostrar u ocultar el menu
MENU_HOLD_TIME = 1.0

MODO_DEPURACION = False   # True: puntos, gesto, FPS y avisos
