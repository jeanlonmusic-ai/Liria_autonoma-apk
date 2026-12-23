import os
import re
import subprocess
import py_compile

CARPETA_APPS = os.path.expanduser("~/apps_creadas_por_liria")
os.makedirs(CARPETA_APPS, exist_ok=True)

def _limpiar_nombre(texto):
    nombre = re.sub(r"[^a-zA-Z0-9_\-]", "_", texto.strip().lower())
    nombre = re.sub(r"_+", "_", nombre).strip("_")
    return nombre if nombre else "mi_app_liria"

def _plantilla_html(titulo, tipo):
    if "calculadora" in tipo:
        cuerpo = """
        <div class="card">
            <h2>Calculadora Liria</h2>
            <input type="text" id="pantalla" readonly placeholder="0">
            <div class="grid">
                <button onclick="add('7')">7</button><button onclick="add('8')">8</button><button onclick="add('9')">9</button><button class="op" onclick="add('/')">÷</button>
                <button onclick="add('4')">4</button><button onclick="add('5')">5</button><button onclick="add('6')">6</button><button class="op" onclick="add('*')">×</button>
                <button onclick="add('1')">1</button><button onclick="add('2')">2</button><button onclick="add('3')">3</button><button class="op" onclick="add('-')">−</button>
                <button class="clr" onclick="limpiar()">C</button><button onclick="add('0')">0</button><button class="eq" onclick="calcular()">=</button><button class="op" onclick="add('+')">+</button>
            </div>
        </div>
        <script>
            const p = document.getElementById('pantalla');
            function add(v){ p.value += v; }
            function limpiar(){ p.value = ''; }
            function calcular(){ try { p.value = Function('"use strict";return (' + p.value + ')')(); } catch(e){ p.value = 'Error'; } }
        </script>"""
    elif "nota" in tipo or "tarea" in tipo:
        cuerpo = """
        <div class="card">
            <h2>Notas de """ + titulo + """</h2>
            <div style="display:flex;gap:8px;">
                <input type="text" id="nueva" placeholder="Escribe una nota...">
                <button class="eq" onclick="agregar()">+</button>
            </div>
            <ul id="lista" style="text-align:left;margin-top:15px;padding-left:20px;"></ul>
        </div>
        <script>
            const lista = document.getElementById('lista');
            const input = document.getElementById('nueva');
            let notas = JSON.parse(localStorage.getItem('liria_notas') || '[]');
            function render(){
                lista.innerHTML = notas.map((n,i) => `<li style="margin:8px 0;">${n} <button onclick="borrar(${i})" style="padding:2px 8px;background:#ef4444;">x</button></li>`).join('');
                localStorage.setItem('liria_notas', JSON.stringify(notas));
            }
            function agregar(){ if(input.value.trim()){ notas.push(input.value.trim()); input.value=''; render(); } }
            function borrar(i){ notas.splice(i,1); render(); }
            render();
        </script>"""
    else:
        cuerpo = f"""
        <div class="card">
            <h2>{titulo}</h2>
            <p>Aplicación generada de forma autónoma por Liria.</p>
            <p id="estado" style="color:#38bdf8;font-weight:bold;">Estado: Activa y lista</p>
            <button class="eq" onclick="document.getElementById('estado').innerText='¡Interacción ejecutada con éxito!'">Probar Acción</button>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{titulo}</title>
    <style>
        body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }}
        .card {{ background: #1e293b; padding: 24px; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.4); width: 90%; max-width: 360px; text-align: center; }}
        input {{ width: 100%; padding: 12px; font-size: 1.2rem; border-radius: 8px; border: none; margin-bottom: 12px; box-sizing: border-box; background: #0f172a; color: #fff; text-align: right; }}
        .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
        button {{ padding: 14px; font-size: 1.1rem; border: none; border-radius: 8px; background: #334155; color: white; cursor: pointer; }}
        button.op {{ background: #0284c7; }}
        button.eq {{ background: #10b981; }}
        button.clr {{ background: #ef4444; }}
    </style>
</head>
<body>
{cuerpo}
</body>
</html>"""

def crear_aplicacion(orden):
    texto = orden.strip()
    es_python = "python" in texto.lower()

    match = re.search(r"(?:llamada|llamado|nombre|de|sobre)\s+([a-zA-Z0-9_\-\s]+)$", texto, re.IGNORECASE)
    nombre_raw = match.group(1).strip() if match else re.sub(
        r"^(?:liria\s+|oye\s+|por favor\s+)?(?:crea|crear|desarrolla|desarrollar|programa|programar|haz|hacer|construye)\s+(?:una\s+|un\s+)?(?:app|aplicacion|aplicación|programa)\s*(?:en\s+python\s*)?",
        "",
        texto,
        flags=re.IGNORECASE
    ).strip()

    nombre_carpeta = _limpiar_nombre(nombre_raw)
    ruta_proyecto = os.path.join(CARPETA_APPS, nombre_carpeta)
    os.makedirs(ruta_proyecto, exist_ok=True)

    if es_python:
        archivo_py = os.path.join(ruta_proyecto, "main.py")
        codigo_py = f'''# Aplicación generada por Liria: {nombre_raw or nombre_carpeta}
def iniciar():
    print("=== App {nombre_raw or nombre_carpeta} (Creada por Liria) ===")
    while True:
        dato = input("Escribe algo (o 'salir'): ")
        if dato.lower() == "salir":
            break
        print(f"Procesado: {{dato.upper()}}")

if __name__ == "__main__":
    iniciar()
'''
        with open(archivo_py, "w", encoding="utf-8") as f:
            f.write(codigo_py)
        try:
            py_compile.compile(archivo_py, doraise=True)
            estado = "y verifiqué que no tiene ningún error de sintaxis"
        except Exception as e:
            estado = f"pero detecté un detalle técnico: {e}"
        return f"Ya desarrollé la aplicación en Python llamada {nombre_raw or nombre_carpeta} en la carpeta apps_creadas_por_liria/{nombre_carpeta}/main.py {estado}."
    else:
        archivo_html = os.path.join(ruta_proyecto, "index.html")
        titulo = (nombre_raw or nombre_carpeta).title()
        with open(archivo_html, "w", encoding="utf-8") as f:
            f.write(_plantilla_html(titulo, texto.lower()))
        return f"Ya programé la aplicación web y móvil llamada {titulo}. Guardé el código completo en apps_creadas_por_liria/{nombre_carpeta}/index.html lista para abrir o compilar en Android."
