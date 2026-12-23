import numpy as np
import json
import os
import re
import urllib.parse
import subprocess
import requests
from bs4 import BeautifulSoup

CARPETA_REDES = "mini_redes_liria"
os.makedirs(CARPETA_REDES, exist_ok=True)

class MiniRedNeuronal:
    def __init__(self, nombre, ocultas=10):
        self.nombre = nombre
        self.ocultas = ocultas
        self.vocabulario = []
        self.clases = []
        self.W1 = None
        self.b1 = None
        self.W2 = None
        self.b2 = None

    def _limpiar(self, texto):
        return re.sub(r'[^\w\s]', '', texto.lower()).strip()

    def _vectorizar(self, frase):
        palabras = self._limpiar(frase).split()
        return np.array([1.0 if w in palabras else 0.0 for w in self.vocabulario])

    def _sigmoide(self, z):
        return 1 / (1 + np.exp(-np.clip(z, -250, 250)))

    def _softmax(self, z):
        exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
        return exp_z / np.sum(exp_z, axis=1, keepdims=True)

    def entrenar(self, dataset, epocas=2000, lr=0.4):
        """dataset: lista de tuplas (frase, nombre_clase)"""
        self.vocabulario = sorted(list(set(
            p for f, _ in dataset for p in self._limpiar(f).split()
        )))
        self.clases = sorted(list(set(c for _, c in dataset)))

        X = np.array([self._vectorizar(f) for f, _ in dataset])
        Y = np.zeros((len(dataset), len(self.clases)))
        for i, (_, c) in enumerate(dataset):
            Y[i, self.clases.index(c)] = 1.0

        np.random.seed(42)
        self.W1 = np.random.randn(len(self.vocabulario), self.ocultas) * 0.5
        self.b1 = np.zeros((1, self.ocultas))
        self.W2 = np.random.randn(self.ocultas, len(self.clases)) * 0.5
        self.b2 = np.zeros((1, len(self.clases)))

        for _ in range(epocas):
            # Forward
            a1 = self._sigmoide(np.dot(X, self.W1) + self.b1)
            a2 = self._softmax(np.dot(a1, self.W2) + self.b2)

            # Backward
            dz2 = a2 - Y
            dW2 = np.dot(a1.T, dz2) / len(X)
            db2 = np.sum(dz2, axis=0, keepdims=True) / len(X)

            da1 = np.dot(dz2, self.W2.T)
            dz1 = da1 * (a1 * (1 - a1))
            dW1 = np.dot(X.T, dz1) / len(X)
            db1 = np.sum(dz1, axis=0, keepdims=True) / len(X)

            self.W2 -= lr * dW2
            self.b2 -= lr * db2
            self.W1 -= lr * dW1
            self.b1 -= lr * db1

        self.guardar()

    def guardar(self):
        ruta_pesos = os.path.join(CARPETA_REDES, f"{self.nombre}_pesos.npz")
        ruta_meta = os.path.join(CARPETA_REDES, f"{self.nombre}_meta.json")
        np.savez(ruta_pesos, W1=self.W1, b1=self.b1, W2=self.W2, b2=self.b2)
        with open(ruta_meta, "w", encoding="utf-8") as f:
            json.dump({"vocabulario": self.vocabulario, "clases": self.clases}, f)

    def cargar(self):
        ruta_pesos = os.path.join(CARPETA_REDES, f"{self.nombre}_pesos.npz")
        ruta_meta = os.path.join(CARPETA_REDES, f"{self.nombre}_meta.json")
        if not os.path.exists(ruta_pesos) or not os.path.exists(ruta_meta):
            return False
        datos = np.load(ruta_pesos)
        self.W1, self.b1, self.W2, self.b2 = datos["W1"], datos["b1"], datos["W2"], datos["b2"]
        with open(ruta_meta, "r", encoding="utf-8") as f:
            meta = json.load(f)
            self.vocabulario = meta["vocabulario"]
            self.clases = meta["clases"]
        return True

    def predecir(self, frase):
        x = self._vectorizar(frase).reshape(1, -1)
        a1 = self._sigmoide(np.dot(x, self.W1) + self.b1)
        probs = self._softmax(np.dot(a1, self.W2) + self.b2)[0]
        idx = int(np.argmax(probs))
        return self.clases[idx], float(probs[idx])


class FabricaDeRedesLiria:
    def __init__(self):
        self.redes = {}
        self._inicializar_red_internet()

    def crear_mini_red(self, nombre, dataset, ocultas=10):
        print(f"[Fábrica Neuronal]: Creando y entrenando mini red '{nombre}'...")
        red = MiniRedNeuronal(nombre, ocultas=ocultas)
        red.entrenar(dataset)
        self.redes[nombre] = red
        print(f"[Fábrica Neuronal]: Mini red '{nombre}' lista y guardada.")
        return red

    def _inicializar_red_internet(self):
        red = MiniRedNeuronal("internet_investigador", ocultas=12)
        if red.cargar():
            self.redes["internet_investigador"] = red
        else:
            dataset_web = [
                ("hola como estas", "charla"),
                ("abre jump paint", "charla"),
                ("dibuja un personaje", "charla"),
                ("metete a internet", "abrir_web"),
                ("entra a internet", "abrir_web"),
                ("abre el navegador", "abrir_web"),
                ("abre chrome", "abrir_web"),
                ("entra a youtube", "abrir_web"),
                ("investiga sobre", "investigar"),
                ("busca informacion de", "investigar"),
                ("averigua que es", "investigar"),
                ("investiga en internet", "investigar"),
                ("dime que dice internet sobre", "investigar"),
                ("busca en google que significa", "investigar")
            ]
            self.crear_mini_red("internet_investigador", dataset_web, ocultas=12)

    def investigar_en_web(self, tema):
        headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) LiriaAssistant/1.0"}
        tema_limpio = tema.strip()
        q = urllib.parse.quote(tema_limpio)
        try:
            # 1. Buscar titulo exacto en Wikipedia
            base_wiki = "https://wikipedia.org"
            ruta_api = "/w/api.php?action=opensearch&search="
            url_search = base_wiki + ruta_api + q + "&limit=1&namespace=0&format=json"
            
            r_s = requests.get(url_search, headers=headers, timeout=8)
            titulo_exacto = tema_limpio
            if r_s.status_code == 200:
                datos_s = r_s.json()
                if len(datos_s) > 1 and len(datos_s[1]) > 0:
                    titulo_exacto = datos_s[1][0]

            # 2. Obtener resumen del articulo
            q_exacto = urllib.parse.quote(titulo_exacto)
            ruta_resumen = "/api/rest_v1/page/summary/"
            url_wiki = base_wiki + ruta_resumen + q_exacto
            
            r = requests.get(url_wiki, headers=headers, timeout=8)
            if r.status_code == 200:
                data = r.json()
                extracto = data.get("extract", "")
                if extracto:
                    oraciones = extracto.split(". ")
                    resumen = ". ".join(oraciones[:2]) + "."
                    return f"Esto encontré sobre {titulo_exacto}: {resumen}"

            # 3. Respaldo en DuckDuckGo HTML
            base_ddg = "https://duckduckgo.com"
            ruta_ddg = "/html/?q="
            url_ddg = base_ddg + ruta_ddg + q
            
            r_ddg = requests.get(url_ddg, headers=headers, timeout=8)
            soup = BeautifulSoup(r_ddg.text, "html.parser")
            resultados = soup.find_all("a", class_="result__snippet")
            if resultados:
                texto_top = resultados[0].get_text(strip=True)
                return f"Según internet sobre {tema_limpio}: {texto_top}"

            return f"No encontré un resumen directo sobre {tema_limpio}."
        except Exception as e:
            return f"Hubo un fallo de conexión al investigar: {e}"

    def procesar(self, orden):
        red_web = self.redes["internet_investigador"]
        intencion, conf = red_web.predecir(orden)

        # Limpiar palabras de comando para aislar el tema
        tema = re.sub(
            r'\b(metete a internet|entra a internet|abre el navegador|abre chrome|investiga sobre|investiga|busca informacion de|averigua que es|en internet|dime que dice internet sobre|busca en google|busca|sobre|que es)\b',
            '',
            orden.lower()
        ).strip()

        if intencion == "investigar" and conf > 0.65 and tema:
            print(f"[MiniRed Internet -> INVESTIGAR ({conf*100:.1f}%)]: Tema='{tema}'")
            resultado = self.investigar_en_web(tema)
            return True, resultado

        elif intencion == "abrir_web" and conf > 0.65:
            print(f"[MiniRed Internet -> ABRIR WEB ({conf*100:.1f}%)]")
            if "youtube" in orden.lower():
                url = "https://youtube.com"
                msg = "Abriendo YouTube en el navegador."
            elif tema:
                url = "https://google.com" + "/search?q=" + urllib.parse.quote(tema)
                msg = f"Metiéndome a internet para buscar {tema}."
            else:
                url = "https://google.com"
                msg = "Entrando a internet."

            try:
                subprocess.run(["termux-open-url", url], check=True)
            except Exception:
                subprocess.run(["adb", "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", url])
            return True, msg

        return False, None

if __name__ == "__main__":
    fabrica = FabricaDeRedesLiria()
    print("\n[Fábrica de Mini Redes activa. Prueba: 'investiga sobre agujeros negros' o 'metete a internet']")
    while True:
        txt = input("Tú: ")
        if txt.lower() == "salir":
            break
        activo, resp = fabrica.procesar(txt)
        print("Liria:", resp if activo else "[Orden delegada a otro módulo]")
