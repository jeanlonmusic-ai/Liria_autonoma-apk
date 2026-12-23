import re
import time
import urllib.parse
import subprocess
import wikipedia

wikipedia.set_lang("es")
wikipedia.set_user_agent("LiriaAssistant/2.0 (Android Termux)")

def buscar_en_google(consulta, abrir_navegador=False):
    limpia = re.sub(
        r"^(?:liria\s+|oye\s+|por favor\s+)?(?:busca\s+en\s+google|buscar\s+en\s+google|googlea|busca|buscar|investiga\s+en\s+google|investiga|consulta\s+en\s+google)\s+(?:sobre\s+|acerca\s+de\s+|que\s+es\s+|qué\s+es\s+)?",
        "",
        consulta.strip(),
        flags=re.IGNORECASE
    ).strip("¿?¡!. ")

    if not limpia:
        return "Dime qué quieres que busque."

    if abrir_navegador:
        q = urllib.parse.quote(limpia)
        url_nav = "https://" + "www.google." + "com/search?q=" + q
        subprocess.run(["am", "start", "-a", "android.intent.action.VIEW", "-d", url_nav], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Abriendo los resultados de {limpia} en Google."

    ultimo_error = ""
    for _ in range(2):
        try:
            resultados = wikipedia.search(limpia, results=2)
            if resultados:
                resumen = wikipedia.summary(resultados[0], sentences=2, auto_suggest=False)
                if resumen and len(resumen) > 30:
                    return f"Esto encontré sobre {limpia}: {resumen[:450]}"
        except wikipedia.exceptions.DisambiguationError as e:
            try:
                resumen = wikipedia.summary(e.options[0], sentences=2, auto_suggest=False)
                return f"Esto encontré sobre {e.options[0]}: {resumen[:450]}"
            except Exception as err_d:
                ultimo_error = str(err_d)
        except Exception as err:
            ultimo_error = str(err)
            time.sleep(1)

    return f"No pude obtener información en línea sobre {limpia} ({ultimo_error})."
