
import cv2
from PIL import Image, ImageTk


class VideoView:

    def __init__(self, video_label):
        self.video_label = video_label
        self.ampliar = False

    def show(self, frame):

        image = Image.fromarray(
            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        )

        ancho = self.video_label.winfo_width()
        alto = self.video_label.winfo_height()

        if self.ampliar and ancho > 1 and alto > 1:
            escala = min(ancho / image.width, alto / image.height)
            image = image.resize(
                (int(image.width * escala), int(image.height * escala))
            )
        photo = ImageTk.PhotoImage(image=image)

        self.video_label.config(image=photo)

        # Mantener una referencia para evitar que Python
        # elimine la imagen antes de mostrarla.
        self.video_label.image = photo
