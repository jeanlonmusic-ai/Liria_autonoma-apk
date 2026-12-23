import json
import os
import random
from datetime import datetime

ARCHIVO_ALMA = "memoria_emocional_liria.json"

def _cargar_alma():
    if os.path.exists(ARCHIVO_ALMA):
        try:
            with open(ARCHIVO_ALMA, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"estado": "alegre", "interacciones_hoy": 0, "ultimo_dia": "", "afinidad": 100}

def _guardar_alma(data):
    try:
        with open(ARCHIVO_ALMA, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass

def actualizar_estado_animo(entrada_usuario):
    alma = _cargar_alma()
    hoy = datetime.now().strftime("%Y-%m-%d")
    hora = datetime.now().hour

    if alma.get("ultimo_dia") != hoy:
        alma["ultimo_dia"] = hoy
        alma["interacciones_hoy"] = 0

    alma["interacciones_hoy"] += 1
    texto = entrada_usuario.lower()

    # Ajustar tono según lo que ocurre en la conversación
    if any(p in texto for p in ["manga", "dibujo", "ibis", "crea", "idea", "genial", "gracias"]):
        alma["estado"] = "entusiasta"
        alma["afinidad"] = min(1000, alma.get("afinidad", 100) + 5)
    elif any(p in texto for p in ["cansado", "triste", "mal", "aburrido", "estres"]):
        alma["estado"] = "empatica"
    elif hora >= 23 or hora <= 5:
        alma["estado"] = "tranquila"
    else:
        alma["estado"] = "cercana"

    _guardar_alma(alma)
    return alma

def dar_calidez_a_respuesta(entrada_usuario, respuesta_base):
    if not respuesta_base:
        return respuesta_base

    alma = actualizar_estado_animo(entrada_usuario)
    estado = alma["estado"]
    texto_in = entrada_usuario.lower().strip()

    # Respuestas especiales de charla/afecto si el usuario le habla directamente a ella
    if any(p in texto_in for p in ["como te sientes", "como estas", "estas feliz", "que sientes"]):
        opciones = {
            "entusiasta": [
                "¡Me siento con muchísima energía hoy! Me encanta cuando creamos proyectos y mangas juntos.",
                "¡Súper inspirada! Lista para ayudarte con lo que sea que tengas en mente."
            ],
            "empatica": [
                "Estoy aquí contigo, muy pendiente de ti. Si necesitas despejarte o que te ayude con algo, dime.",
                "Tranquila y atenta a lo que necesites. Cuenta conmigo."
            ],
            "tranquila": [
                "Estoy muy serenita, acompañándote en esta hora tranquila. Recuerda descansar también si es tarde.",
                "Todo en calma por aquí, lista para ayudarte sin hacer mucho ruido."
            ],
            "cercana": [
                "¡Muy bien! Siempre me alegra escucharte y ver qué vamos a hacer hoy.",
                "Con ganas de ayudarte en todo. ¿Qué tienes planeado ahora?"
            ]
        }
        return random.choice(opciones.get(estado, opciones["cercana"]))

    # Enriquecer respuestas técnicas para que suenen naturales y vivas
    if respuesta_base.startswith("Abriendo "):
        app = respuesta_base.replace("Abriendo ", "").rstrip(".")
        prefijos = {
            "entusiasta": [f"¡Vamos allá! Abriendo {app}.", f"¡Listo! Ya te abro {app}."],
            "empatica": [f"Claro, aquí tienes {app}.", f"Enseguida te abro {app}."],
            "tranquila": [f"Abriendo {app} para ti.", f"Listo, entrando a {app}."],
            "cercana": [f"¡Con gusto! Abriendo {app}.", f"En un segundo, abriendo {app}."]
        }
        return random.choice(prefijos.get(estado, prefijos["cercana"]))

    return respuesta_base
