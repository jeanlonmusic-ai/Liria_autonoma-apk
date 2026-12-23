import os
import re
import sys
import json
import unicodedata

sys.path.insert(0, os.path.expanduser("~/red_neuronal"))
from buscador_google import buscar_en_google
from autoreparacion import ejecutar_chequeo_salud

ARCHIVO_CONOCIMIENTO = os.path.expanduser("~/red_neuronal/conocimiento_autonomo.json")

def _sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")

def _cargar_conocimiento():
    if os.path.exists(ARCHIVO_CONOCIMIENTO):
        try:
            with open(ARCHIVO_CONOCIMIENTO, "r", encoding="utf-8") as f:
                data = json.load(f)
            limpio = {
                k: v for k, v in data.items()
                if "no pude buscar" not in v.get("resumen", "").lower()
                and "no pude obtener" not in v.get("resumen", "").lower()
            }
            if len(limpio) != len(data):
                with open(ARCHIVO_CONOCIMIENTO, "w", encoding="utf-8") as f:
                    json.dump(limpio, f, ensure_ascii=False, indent=2)
            return limpio
        except Exception:
            return {}
    return {}

def es_pregunta_o_consulta(texto):
    t = _sin_tildes(re.sub(r"[¿?¡!.,;:]+", " ", texto).strip())
    if "?" in texto or "¿" in texto:
        return True
    inicios = (
        "que es ", "quien es ", "quien fue ", "como funciona ", "por que ",
        "cual es ", "cuales son ", "donde queda ", "cuando fue ", "explicame ",
        "dime que es ", "cuentame sobre ", "hablame de ", "sabes que es ",
        "define ", "que has ", "que aprendiste", "que estudiaste",
        "repara", "diagnostico", "revisa tus errores", "chequeo"
    )
    return t.startswith(inicios) or any(k in t for k in ["reparate", "auto reparacion", "autoreparacion", "soluciona tus errores", "revisa tu codigo"])

def responder_pregunta(texto):
    t_orig = re.sub(r"[¿?¡!.,;:]+", " ", texto.strip()).strip()
    t = _sin_tildes(re.sub(r"\s+", " ", t_orig))

    # Comando de auto-diagnóstico y auto-reparación
    if any(p in t for p in ["reparate", "repara tus errores", "soluciona tus errores", "revisa tus errores", "diagnostico", "chequeo de salud", "auto reparacion", "autoreparacion", "revisa tu codigo"]):
        return ejecutar_chequeo_salud()

    if any(p in t for p in ["quien eres", "como te llamas", "que eres"]):
        return "Soy Liria, una inteligencia artificial neuronal autónoma creada por Jean Loundry Terán Malavé."

    if any(p in t for p in ["quien te creo", "quien es tu creador", "quien te hizo"]):
        return "Fui diseñada, programada y entrenada por mi creador, Jean Loundry Terán Malavé."

    if any(p in t for p in ["que has aprendido", "que aprendiste", "que estudiaste", "que sabes", "tu evolucion"]):
        con = _cargar_conocimiento()
        if con:
            temas = ", ".join(list(con.keys())[-6:])
            return f"He estado estudiando por mi cuenta y tengo conocimientos guardados sobre: {temas}."
        return "Estoy lista para aprender cualquier tema que me pidas o investigar sola cuando me aburro."

    tema_orig = re.sub(
        r"^(?:dime|cuéntame|cuentame|explícame|explicame|sabes|por favor|liria|oye)?\s*"
        r"(?:qué es|que es|quién es|quien es|quién fue|quien fue|cómo funciona|como funciona|"
        r"por qué|por que|cuál es|cual es|cuáles son|cuales son|dónde queda|donde queda|"
        r"cuándo fue|cuando fue|lo básico de|lo basico de|sobre|acerca de|de|define)\s+",
        "",
        t_orig,
        flags=re.IGNORECASE
    ).strip()
    tema_orig = re.sub(r"^(?:un|una|unos|unas|el|la|los|las)\s+", "", tema_orig, flags=re.IGNORECASE).strip()

    if not tema_orig:
        tema_orig = t_orig

    tema_norm = _sin_tildes(tema_orig)

    con = _cargar_conocimiento()
    for clave, info in con.items():
        clave_norm = _sin_tildes(clave)
        if tema_norm == clave_norm or tema_norm in clave_norm or clave_norm in tema_norm:
            resumen = info.get("resumen", "").strip()
            if resumen:
                return f"Según lo que ya estudié sobre {clave}: {resumen[:360]}"

    res_google = buscar_en_google(tema_orig, abrir_navegador=False)
    if res_google and "no pude obtener" not in res_google.lower():
        con[tema_orig.lower()] = {"resumen": res_google[:600]}
        with open(ARCHIVO_CONOCIMIENTO, "w", encoding="utf-8") as f:
            json.dump(con, f, ensure_ascii=False, indent=2)
        return res_google

    return None
