
import cv2


class CameraManager:

    def __init__(self, width=960, height=540):
        self.width = width
        self.height = height
        self.cap = None

    def open_camera(self, index):

        backends = [
            cv2.CAP_DSHOW,
            cv2.CAP_MSMF
        ]

        for backend in backends:

            camera = cv2.VideoCapture(index, backend)

            if camera.isOpened():

                camera.set(
                    cv2.CAP_PROP_FRAME_WIDTH,
                    self.width
                )

                camera.set(
                    cv2.CAP_PROP_FRAME_HEIGHT,
                    self.height
                )

                for _ in range(3):
                    success, frame = camera.read()

                    if success and frame is not None:
                        return camera

            camera.release()

        return None

    def find_cameras(self, max_cameras=10):

        available_cameras = {}

        for index in range(max_cameras):

            camera = self.open_camera(index)

            if camera is not None:
                camera.release()

                name = f"Camara {index}"
                available_cameras[name] = index

        return available_cameras

    def select_camera(self, index):

        self.release()

        self.cap = self.open_camera(index)

        return self.cap is not None

    def read(self):

        if self.cap is None:
            return False, None

        return self.cap.read()

    def is_open(self):
        return self.cap is not None and self.cap.isOpened()

    def release(self):

        if self.cap is not None:
            self.cap.release()
            self.cap = None
