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

## Pregunta 21

**¿Cuántos inquilinos cumplen con lo que busco en un compañero de departamento?**

Pedí tres condiciones a la vez: que no fume, que sea ordenado y que no ponga la música alta.

| Filtro | Personas | % del total |
|---|---|---|
| Todos | 12,000 | 100.00 % |
| No fuma | 6,261 | 52.18 % |
| Además es ordenado | 3,775 | 31.46 % |
| Además no pone música alta | 2,745 | 22.88 % |

![Personas que quedan con cada filtro](figuras/p21.png)

**Respuesta:** cumplen las tres condiciones **2,745 personas (22.88 %)**, más o menos una de cada cuatro o cinco. El filtro que más gente quita es el de fumar, que deja fuera a casi la mitad.

**Mis predicciones**

| Lo que yo creía | Resultado | ¿Acerté? |
|---|---|---|
| Quien toca un instrumento y pone música alta es más nocturno | 73.85 % de nocturnos contra 31.86 % en el resto | Sí |
| Quien tiene mascotas cuenta con menos presupuesto | mediana de $9,600 contra $8,900 sin mascotas | No, es al revés |

**Lo que los datos no dicen:** también me importa que sea responsable, amable, atento, puntual y que respete las cosas de los demás, pero el archivo no tiene columnas para eso. Cumplir los tres filtros sirve para hacer una primera lista, no para elegir.
