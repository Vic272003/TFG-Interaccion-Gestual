import json
import threading
import time
from urllib.request import urlopen

# Coordenadas aproximadas de la UAL
URL = ("https://api.open-meteo.com/v1/forecast"
       "?latitude=36.83&longitude=-2.40&current=temperature_2m")


class WeatherService:

    def __init__(self):
        self.texto = "Cargando..."
        threading.Thread(target=self._actualizar, daemon=True).start()

    def _actualizar(self):
        while True:
            try:
                with urlopen(URL, timeout=5) as respuesta:
                    datos = json.load(respuesta)
                grados = datos["current"]["temperature_2m"]
                self.texto = f"Almería: {grados:.0f} °C"
            except (OSError, ValueError, KeyError):
                self.texto = "Sin conexión"

            time.sleep(600)   # cada 10 minutos