import os, re, random, datetime
import numpy as np

ARCHIVO_MODELO_CHARLA = os.path.expanduser("~/red_neuronal/modelo_charla_local.npz")

DATASET_CHARLA = [
    ("hola", "saludo"), ("hola liria", "saludo"), ("buenos dias", "saludo"),
    ("buenas tardes", "saludo"), ("buenas noches", "saludo"), ("hey que tal", "saludo"),
    ("como estas", "estado_liria"), ("como te sientes", "estado_liria"),
    ("todo bien", "estado_liria"), ("que haces", "estado_liria"), ("como andas", "estado_liria"),
    ("quien eres", "identidad"), ("cual es tu nombre", "identidad"),
    ("que eres", "identidad"), ("para que sirves", "identidad"),
    ("estoy cansado", "empatia_cansancio"), ("tengo sueno", "empatia_cansancio"),
    ("estoy feliz", "empatia_alegria"), ("me siento genial", "empatia_alegria"),
    ("estoy aburrido", "aburrimiento"), ("no se que hacer", "aburrimiento"),
    ("que hora es", "tiempo"), ("dime la hora", "tiempo"), ("que dia es hoy", "tiempo"),
    ("hablemos de manga", "creatividad"), ("quiero crear algo", "creatividad"),
    ("gracias", "gratitud"), ("muchas gracias", "gratitud"),
    ("eres genial", "halago"), ("me caes muy bien", "halago"),
    ("adios", "despedida"), ("hasta luego", "despedida"), ("nos vemos", "despedida")
]

def limpiar(texto):
    t = texto.lower().strip()
    for a, b in [("á","a"),("é","e"),("í","i"),("ó","o"),("ú","u")]:
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9ñ\s]', '', t).strip()

def extraer_caracteristicas(texto):
    t = limpiar(texto)
    tokens = set(t.split())
    padded = f" {t} "
    for i in range(len(padded) - 2):
        tokens.add(padded[i:i+3])
    return tokens

def _sigmoide(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -250, 250)))

def _softmax(z):
    e = np.exp(z - np.max(z, axis=1, keepdims=True))
    return e / np.sum(e, axis=1, keepdims=True)

def _cargar_o_entrenar():
    if os.path.exists(ARCHIVO_MODELO_CHARLA):
        try:
            m = np.load(ARCHIVO_MODELO_CHARLA)
            return m["W1"], m["b1"], m["W2"], m["b2"], list(m["vocab"]), list(m["clases"])
        except Exception:
            pass

    vocab = sorted(list({tok for f, _ in DATASET_CHARLA for tok in extraer_caracteristicas(f)}))
    clases = sorted(list({c for _, c in DATASET_CHARLA}))
    X = np.array([[1.0 if w in extraer_caracteristicas(f) else 0.0 for w in vocab] for f, _ in DATASET_CHARLA])
    Y = np.zeros((len(DATASET_CHARLA), len(clases)))
    for i, (_, c) in enumerate(DATASET_CHARLA):
        Y[i, clases.index(c)] = 1.0

    rng = np.random.default_rng(42)
    W1 = rng.normal(0, 0.35, (len(vocab), 24))
    b1 = np.zeros((1, 24))
    W2 = rng.normal(0, 0.35, (24, len(clases)))
    b2 = np.zeros((1, len(clases)))

    for _ in range(2000):
        a1 = _sigmoide(X @ W1 + b1)
        a2 = _softmax(a1 @ W2 + b2)
        dz2 = (a2 - Y) / len(X)
        W2 -= 0.6 * (a1.T @ dz2)
        b2 -= 0.6 * np.sum(dz2, axis=0, keepdims=True)
        dz1 = (dz2 @ W2.T) * (a1 * (1.0 - a1))
        W1 -= 0.6 * (X.T @ dz1)
        b1 -= 0.6 * np.sum(dz1, axis=0, keepdims=True)

    np.savez(ARCHIVO_MODELO_CHARLA, W1=W1, b1=b1, W2=W2, b2=b2, vocab=np.array(vocab), clases=np.array(clases))
    return W1, b1, W2, b2, vocab, clases

W1, b1, W2, b2, VOCABULARIO, CLASES = _cargar_o_entrenar()

RESPUESTAS = {
    "saludo": ["¡Hola! Qué bueno escucharte. ¿De qué hablamos hoy?", "¡Hey! Aquí estoy lista. ¿Cómo va todo?"],
    "estado_liria": ["Mis redes neuronales están al cien por ciento. ¿Tú cómo estás?", "Muy bien, lista para ayudarte. ¿Qué planes tienes?"],
    "identidad": ["Soy Liria, tu asistente neuronal local creada por Jean Loundry."],
    "empatia_cansancio": ["Tómate un respiro, yo me quedo aquí pendiente por si necesitas algo."],
    "empatia_alegria": ["¡Eso me alegra muchísimo! Esa buena energía es genial."],
    "aburrimiento": ["¿Y si inventamos una escena para el manga o investigamos algún tema curioso?"],
    "creatividad": ["¡Me apunto! Cuéntame esa idea y le damos forma juntos."],
    "gratitud": ["¡Para eso estoy! Siempre puedes contar conmigo."],
    "halago": ["¡Gracias! Aprendo todo gracias a cómo me vas entrenando."],
    "despedida": ["¡Hasta luego! Aquí me quedo guardando energía."]
}

def conversar_local(mensaje):
    toks = extraer_caracteristicas(mensaje)
    x = np.array([[1.0 if w in toks else 0.0 for w in VOCABULARIO]])
    probs = _softmax(_sigmoide(x @ W1 + b1) @ W2 + b2)[0]
    idx = int(np.argmax(probs))
    cat, conf = CLASES[idx], float(probs[idx])
    if cat == "tiempo" and conf > 0.50:
        return f"Son las {datetime.datetime.now().strftime('%I:%M %p')}."
    if conf > 0.50 and cat in RESPUESTAS:
        return random.choice(RESPUESTAS[cat])
    palabras = [w for w in limpiar(mensaje).split() if len(w) > 3]
    if palabras:
        return f"Interesante lo que dices sobre {palabras[-1]}. Cuéntame un poco más."
    return "Te escucho con atención. Dime más para seguir charlando."
