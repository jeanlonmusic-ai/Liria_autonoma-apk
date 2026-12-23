import datetime
import subprocess
import json
import time
import threading
import os

os.environ["TZ"] = "America/Caracas"
time.tzset()

def obtener_datos_bateria():
    try:
        salida = subprocess.check_output(["termux-battery-status"], timeout=3)
        return json.loads(salida)
    except Exception:
        return None

def analizar_energia_avanzada():
    datos = obtener_datos_bateria()
    if not datos:
        return "No logro acceder a los sensores de energía en este momento."

    pct = datos.get("percentage", 0)
    temp = datos.get("temperature", 0.0)
    estado = datos.get("status", "UNKNOWN")
    corriente_ma = abs(datos.get("current_average", 0)) / 1000.0
    carga_mah = datos.get("charge_counter", 0) / 1000.0

    if estado == "CHARGING":
        fuente = "corriente directa" if datos.get("plugged") == "AC" else "USB"
        info_tiempo = f"Cargando por {fuente} al {pct}%."
    elif estado == "FULL":
        info_tiempo = "Batería al 100%. Ya puedes desconectar el cargador."
    else:
        if corriente_ma > 0 and carga_mah > 0:
            horas_restantes = carga_mah / corriente_ma
            h = int(horas_restantes)
            m = int((horas_restantes - h) * 60)
            info_tiempo = f"Tienes {pct}% de batería. Al ritmo de consumo actual te quedan unas {h} horas y {m} minutos."
        else:
            info_tiempo = f"Tienes {pct}% de batería disponible."

    alerta_calor = ""
    if temp >= 43.0:
        alerta_calor = f" Atención: la temperatura está alta ({temp} grados), conviene dejar enfriar el equipo."
    elif temp >= 40.5:
        alerta_calor = f" El equipo está tibio ({temp} grados)."

    return info_tiempo + alerta_calor

def obtener_tiempo_contextual():
    ahora = datetime.datetime.now()
    hora_12 = ahora.strftime("%I:%M %p").lstrip("0")
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    
    dia_semana = dias[ahora.weekday()]
    fecha_texto = f"{dia_semana} {ahora.day} de {meses[ahora.month - 1]}"
    
    h = ahora.hour
    if 5 <= h < 12:
        contexto = "Buenos días."
    elif 12 <= h < 19:
        contexto = "Buenas tardes."
    elif 19 <= h < 23:
        contexto = "Buenas noches."
    else:
        contexto = "Es bastante tarde, recuerda descansar."

    return f"{contexto} Son las {hora_12} del {fecha_texto}."

def procesar_telemetria(texto_usuario):
    t = texto_usuario.lower()
    claves_bateria = ["batería", "bateria", "carga", "porcentaje", "energía", "energia", "temperatura", "caliente"]
    if any(p in t for p in claves_bateria):
        return analizar_energia_avanzada()

    claves_tiempo = ["hora", "qué día", "que dia", "fecha", "reloj", "tiempo es"]
    if any(p in t for p in claves_tiempo):
        return obtener_tiempo_contextual()

    return None

def iniciar_vigilante(funcion_hablar):
    def bucle_vigilancia():
        ultima_alerta = 0
        while True:
            datos = obtener_datos_bateria()
            if datos:
                pct = datos.get("percentage", 100)
                temp = datos.get("temperature", 0)
                estado = datos.get("status", "")
                ahora = time.time()

                if ahora - ultima_alerta > 900:
                    if pct <= 15 and estado == "DISCHARGING":
                        funcion_hablar(f"Aviso: queda solo {pct}% de batería. Conecta el cargador pronto.")
                        ultima_alerta = ahora
                    elif temp >= 44.0:
                        funcion_hablar(f"Alerta térmica: el teléfono alcanzó los {temp} grados.")
                        ultima_alerta = ahora
            time.sleep(60)

    hilo = threading.Thread(target=bucle_vigilancia, daemon=True)
    hilo.start()
