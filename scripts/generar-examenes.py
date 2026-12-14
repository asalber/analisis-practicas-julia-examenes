#!/usr/bin/env python3
"""Genera los capítulos Quarto de los exámenes a partir de los ficheros de R/exams.

Lee los scripts examen-julia-AAAA-MM-DD.R del repositorio de ejercicios, extrae la
fecha y las preguntas de desarrollo (vector `desarrollo`), convierte cada pregunta .Rmd
en un ejercicio con su solución plegable y escribe examen-AAAA-MM-DD.qmd en la raíz
del proyecto. Las imágenes que usan las preguntas se copian en img/examen-AAAA-MM-DD/.

Uso: python3 scripts/generar-examenes.py [RUTA_ANALISIS_JULIA]
"""

import re
import shutil
import sys
from pathlib import Path

PROYECTO = Path(__file__).resolve().parent.parent
ORIGEN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "/run/media/alf/datos/misrepositorios/docencia/repositorio-ejercicios/analisis-julia")
LETRAS = "abcdefghijklmnopqrstuvwxyz"


def vector_r(codigo, nombre):
    """Devuelve los elementos del vector `nombre <- c(...)` de un script de R."""
    m = re.search(rf"^{nombre}\s*<-\s*c\((.*?)\)", codigo, re.S | re.M)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def secciones(texto):
    """Divide un .Rmd de R/exams en sus secciones (título subrayado con = o -)."""
    texto = re.sub(r"```\{r.*?```\n*", "", texto, flags=re.S)  # chunks de R ocultos
    partes = re.split(r"^(\w[\w-]*)\n[=]{3,}\n", texto, flags=re.M)
    return {partes[i]: partes[i + 1].strip() for i in range(1, len(partes), 2)}


def separar_answerlist(bloque):
    """Separa el texto de una sección de su Answerlist (si la tiene)."""
    m = re.search(r"^Answerlist\n-{3,}\n(.*)", bloque, re.S | re.M)
    if not m:
        return bloque.strip(), []
    items = re.split(r"^\* ", m.group(1).strip(), flags=re.M)
    return bloque[:m.start()].strip(), [i.strip() for i in items if i.strip()]


def meta(bloque):
    return dict(re.findall(r"^(\w+):\s*(.*)$", bloque, re.M))


def lista(items):
    """Lista ordenada con letras, sangrando las líneas de continuación."""
    lineas = []
    for item in items:
        primera, *resto = item.split("\n")
        lineas.append(f"a.  {primera}")
        lineas += [("    " + l) if l else "" for l in resto]
    return "\n".join(lineas)


PUNTOS = r"\((?:[\d.,]+ puntos?(?: por (?:cada )?error)?)\)"


def sin_puntuacion(texto):
    """Elimina las puntuaciones y los criterios de corrección del texto."""
    texto = re.sub(r"(?m)^Criterios\b.*\n?", "", texto)             # criterios de corrección
    texto = re.sub(rf"(?m)^(\w\.\s+){PUNTOS}\s*", r"\1", texto)  # a.  (1 punto) ...
    texto = re.sub(rf"\s*{PUNTOS}", "", texto)                    # ... (0,5 puntos)
    return texto.strip()


def ejercicio(n, ruta, imgdir, destino_img):
    sec = secciones(ruta.read_text(encoding="utf-8"))
    pregunta, opciones = separar_answerlist(sec["Question"])
    solucion, explicaciones = separar_answerlist(sec.get("Solution", ""))
    info = meta(sec["Meta-information"])

    # Imágenes: se copian a img/examen-fecha/ y se reescriben las rutas.
    def imagen(m):
        nombre = m.group(2)
        shutil.copy2(imgdir / nombre, destino_img / nombre)
        return f"{m.group(1)}img/{destino_img.name}/{nombre})"
    regex_img = re.compile(r"(!\[[^\]]*\]\()([^)/]+\.(?:png|jpg|svg|pdf))\)")

    pregunta, solucion = sin_puntuacion(pregunta), sin_puntuacion(solucion)

    partes = [f":::{{#exr-{n}}}", pregunta]
    if opciones:
        partes.append(lista(opciones))
    partes.append(":::")

    sol = ["", ':::{.callout-tip collapse="true"}', "## Solución"]
    if info.get("extype") == "schoice":
        correcta = info["exsolution"].index("1")
        sol.append(f"**Respuesta correcta: {LETRAS[correcta]}.**\n")
    sol.append(solucion)
    if explicaciones:
        sol += ["", lista(explicaciones)]
    sol.append(":::")

    texto = "\n\n".join(partes) + "\n" + "\n".join(sol)
    return regex_img.sub(imagen, texto)


def examen(script):
    codigo = script.read_text(encoding="utf-8")
    fecha = re.search(r'^date\s*<-\s*"([\d-]+)"', codigo, re.M).group(1)
    desarrollo = vector_r(codigo, "desarrollo")
    destino_img = PROYECTO / "img" / f"examen-{fecha}"
    destino_img.mkdir(parents=True, exist_ok=True)

    preguntas = ORIGEN / "preguntas"
    cuerpo = [f"---\ntitle: {fecha} <br>Examen de Análisis con Julia\nlang: es\ndate: {fecha}\n---\n"]
    # Solo se incluyen las preguntas de desarrollo (no las de opción múltiple).
    for n, p in enumerate(desarrollo, start=1):
        cuerpo.append(ejercicio(n, preguntas / p, ORIGEN / "img", destino_img) + "\n")
    if not any(destino_img.iterdir()):
        destino_img.rmdir()

    salida = PROYECTO / f"examen-{fecha}.qmd"
    salida.write_text("\n".join(cuerpo), encoding="utf-8")
    return salida


if __name__ == "__main__":
    for script in sorted((ORIGEN / "examenes").glob("examen-julia-*.R")):
        print("Generado", examen(script).relative_to(PROYECTO))
