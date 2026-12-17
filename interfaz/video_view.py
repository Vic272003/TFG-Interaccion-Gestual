
import cv2
from PIL import Image, ImageTk


class VideoView:

    def __init__(self, video_label):
        self.video_label = video_label

    def show(self, frame):

        image = Image.fromarray(
            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        )

        photo = ImageTk.PhotoImage(image=image)

        self.video_label.config(image=photo)

        # Mantener una referencia para evitar que Python
        # elimine la imagen antes de mostrarla.
        self.video_label.image = photo
