import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liria_charla_local import conversar_local
from personalidad_humana import humanizar_respuesta
from respondedor import es_pregunta_o_consulta, responder_pregunta
from buscador_google import buscar_en_google

print("\n=== LIRIA AI AUTÓNOMA ===")
print("Escribe tu mensaje o 'salir' para cerrar.\n")

while True:
    try:
        txt = input("Tú: ").strip()
        if not txt: continue
        if txt.lower() in ["salir", "exit"]: break
        if txt.lower().startswith(("busca ", "googlea ")):
            resp = buscar_en_google(txt, abrir_navegador=False)
        elif es_pregunta_o_consulta(txt):
            resp = responder_pregunta(txt) or conversar_local(txt)
        else:
            resp = conversar_local(txt)
        print(f"Liria: {humanizar_respuesta(resp, txt)}\n")
    except KeyboardInterrupt:
        break
