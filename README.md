# EDA de inquilinos

Si tuviera que compartir departamento, buscaría a una mujer responsable, amable, ordenada y tranquila, que respete las cosas de los demás. Este proyecto explora 12,170 perfiles de posibles inquilinos para ver qué tanto de eso se puede saber con datos: qué hábitos tienen, cuánto pueden pagar y qué características suelen ir juntas.

**Autora:** Laura Daniela Hernández Gómez · Introducción a la Ciencia de Datos

## Archivos

| Archivo | Contenido |
|---|---|
| `eda_inquilinos.py` | Limpieza y análisis completo |
| `PRACTICA_2_DANIELA_HERNANDEZ.ipynb` | Cuaderno original con las explicaciones |
| `ds_inquilinos_ruido.csv` | Datos: 12,170 filas y 21 columnas |
| `figuras/` | Gráficas, con el número de la pregunta (`p12.png` es la 12) |

## Cómo ejecutarlo

```
pip install -r requirements.txt
python eda_inquilinos.py
```

## Limpieza

Se corrigieron nombres de columna, textos inconsistentes, faltantes disfrazados y valores imposibles, y se quitaron 170 filas repetidas. Quedan **12,000 personas** y ningún faltante.

## Hallazgos principales

- Los nocturnos fuman el doble que los madrugadores: 66.43 % contra 31.04 %.
- Quien toca un instrumento suele poner la música alta: 73.46 %, contra 31.66 % de quienes no tocan.
- A mayor nivel educativo, mayor presupuesto de renta: de 8,033.89 pesos en promedio con primaria a 9,911.50 con universidad.
- Las variables numéricas casi no se relacionan entre sí; la correlación más alta es r = 0.16, entre edad y presupuesto.

![Fumadores según el ritmo de vida](figuras/p16.png)
