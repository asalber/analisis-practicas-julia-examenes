# Exámenes de Análisis con Julia

Exámenes de las prácticas de Análisis Matemático con Julia, publicados como libro Quarto en la carpeta `docs`.

## Añadir un examen

Los capítulos `examen-AAAA-MM-DD.qmd` se generan a partir de los exámenes de R/exams del repositorio de ejercicios (`analisis-julia/examenes/examen-julia-AAAA-MM-DD.R`):

```sh
python3 scripts/generar-examenes.py [ruta/a/analisis-julia]
```

Después hay que añadir el nuevo capítulo a la lista `chapters` de `_quarto.yml` y renderizar con `quarto render`.
