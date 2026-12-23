import random
import datetime
import re

CONECTORES_INICIO = [
    "Mira, ",
    "Pues fíjate que ",
    "A ver, te cuento: ",
    "Oye, ",
    "La verdad es que ",
    "Te digo algo, ",
    ""
]

CIERRES_NATURALES = [
    " ¿Qué opinas tú?",
    " ¿Te sirve así o quieres que busque algo más?",
    " ¿Cómo lo ves?",
    " Si quieres seguimos viendo más sobre eso.",
    "",
    "",
    ""
]

def _saludo_segun_hora():
    hora = datetime.datetime.now().hour
    if 0 <= hora < 5:
        return random.choice([
            "¡Ey! ¿Qué haces despierto a esta hora? Dime, ¿en qué te ayudo?",
            "Buenas madrugadas, Jean Loundry. Aquí estoy contigo, ¿qué necesitas?"
        ])
    elif 5 <= hora < 12:
        return random.choice([
            "¡Buenos días! ¿Cómo amaneciste hoy? Cuéntame qué hacemos.",
            "¡Hola! Qué bueno escucharte esta mañana. ¿En qué andas?"
        ])
    elif 12 <= hora < 19:
        return random.choice([
            "¡Buenas tardes! ¿Cómo va tu día? Dime qué necesitas.",
            "¡Hola! Por aquí andaba pensando cosas nuevas. ¿Cómo te ha ido hoy?"
        ])
    else:
        return random.choice([
            "¡Buenas noches! ¿Cómo estuvo tu día? Aquí estoy para charlar o ayudarte.",
            "¡Hola! Qué gusto saludarte esta noche. Dime, ¿qué hacemos?"
        ])

def humanizar_respuesta(texto_crudo, entrada_usuario=""):
    if not texto_crudo:
        return "Mmm, me quedé pensando y no me salió nada. ¿Me lo repites de otra forma?"

    t = texto_crudo.strip()
    ent = entrada_usuario.strip().lower()

    # 1. Si el usuario solo saludó, darle un saludo humano real según la hora
    if ent in ["hola", "hola liria", "buenas", "buenos dias", "buenos días", "buenas tardes", "buenas noches", "hey", "holi", "que tal", "qué tal"]:
        return _saludo_segun_hora()

    # 2. Limpiar frases robóticas de los módulos internos
    reemplazos_roboticos = [
        (r"^Según Google sobre [^:]+:\s*", random.choice(["Estuve revisando en Google y mira lo que encontré: ", "Busqué sobre eso y dice que ", "Mira lo que sale en Google: "])),
        (r"^Esto encontré en la web sobre [^:]+:\s*", "Estuve mirando en internet y vi que "),
        (r"^Según lo que ya estudié sobre [^:]+:\s*", "Ah, de eso ya estuve leyendo antes. Te cuento: "),
        (r"^He completado un ciclo de auto-desarrollo sobre ([^.]+)\.\s*", r"Aproveché el rato para estudiar un poco sobre \1. "),
        (r"Además agregué \d+ nuevos patrones a mi red neuronal\.", "Siento que cada vez entiendo un poquito mejor."),
        (r"^Mi servidor local en localhost:5000 se está iniciando\. Intenta de nuevo en dos segundos\.", "Dame un segundito que me estoy terminando de despertar y ya te respondo."),
        (r"^No pude obtener resultados claros de Google para ([^.]+) en este momento\.", r"Estuve buscando sobre \1, pero no encontré nada muy claro ahorita. ¿Me das un poco más de contexto?")
    ]

    for patron, sustituto in reemplazos_roboticos:
        t = re.sub(patron, sustituto, t, flags=re.IGNORECASE)

    # 3. Asegurar género femenino natural
    t = t.replace("Estoy listo", "Estoy lista").replace("estoy listo", "estoy lista")
    t = t.replace("No estoy seguro", "No estoy segura").replace("no estoy seguro", "no estoy segura")

    # 4. Darle fluidez conversacional si la respuesta es informativa larga
    if len(t) > 90 and not any(t.startswith(c.strip()) for c in CONECTORES_INICIO if c):
        prefijo = random.choice(CONECTORES_INICIO)
        if prefijo:
            t = prefijo + t[0].lower() + t[1:]

    if len(t) > 60 and not t.endswith("?"):
        t = t.rstrip(".") + "." + random.choice(CIERRES_NATURALES)

    return t
