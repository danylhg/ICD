"""EDA de perfiles de inquilinos (Práctica 2, Introducción a la Ciencia de Datos).

Autora: Laura Daniela Hernández Gómez
Uso: python eda_inquilinos.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # guarda las gráficas sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sys.stdout.reconfigure(encoding="utf-8")  # acentos correctos en Windows

CARPETA = Path(__file__).resolve().parent
FIGURAS = CARPETA / "figuras"
FIGURAS.mkdir(exist_ok=True)
CSV = CARPETA / "ds_inquilinos_ruido.csv"


def guardar(nombre):
    """Guarda la gráfica actual en figuras/ y la cierra."""
    plt.savefig(FIGURAS / f"{nombre}.png", bbox_inches="tight")
    plt.close()


# ============================================================
# Carga de datos
# ============================================================
plt.rcParams.update({
    "figure.figsize": (8, 4.5), "figure.dpi": 110,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e7e7e7", "axes.axisbelow": True,
    "axes.titleweight": "bold", "font.size": 10,
})
color1 = "#257de0"
color2 = "#f47230"
relleno = "#cce3fd"

inq_original = pd.read_csv(CSV)
inq = inq_original.copy()
print(inq.head())

# ============================================================
# A. Conocer los datos
# ============================================================

# --- 1. Tamaño y tipos
print("\n--- 1. Tamaño y tipos")
filas, columnas = inq.shape
print("filas:", filas, "| columnas:", columnas)
print(inq.dtypes)

# revisar qué tiene presupuesto_renta que no lo deja ser número
renta_txt = inq["presupuesto_renta"].dropna().astype(str)
raros = renta_txt[~renta_txt.str.isdigit()]
print("\nvalores que no son solo dígitos:", len(raros))
print(raros.head(8).tolist())

# --- 2. Nombres de columna
print("\n--- 2. Nombres de columna")
print(list(inq.columns))
mal_nombre = []
for col in inq.columns:
    if col != col.strip().lower():
        mal_nombre.append(col)
print("con problema:", mal_nombre)

inq.columns = [col.strip().lower() for col in inq.columns]
print("corregidas:", list(inq.columns))

# --- 3. Faltantes reales
print("\n--- 3. Faltantes reales")
nan_col = inq.isna().sum()
tabla_nan = pd.DataFrame({"NaN": nan_col, "%": (nan_col / len(inq) * 100).round(2)})
tabla_nan = tabla_nan.sort_values("NaN", ascending=False)
print(tabla_nan)
print("total NaN:", nan_col.sum())
print("la que más tiene:", nan_col.idxmax(), nan_col.max())

# --- 4. Faltantes disfrazados
print("\n--- 4. Faltantes disfrazados")
cols_texto = inq.select_dtypes(exclude="number").columns.tolist()

# cuántos N/A había en el archivo (pandas los cambia solo a NaN)
sin_convertir = pd.read_csv(CSV, keep_default_na=False, dtype=str)
print("N/A en el archivo:", (sin_convertir == "N/A").sum().sum())

vacios = ["?", "-", "sin dato"]
for v in vacios:
    print(f"'{v}':", (inq[cols_texto] == v).sum().sum())
print("total:", inq[cols_texto].isin(vacios).sum().sum())
print("\npor columna:")
print(inq[cols_texto].isin(vacios).sum()[lambda s: s > 0])

inq[cols_texto] = inq[cols_texto].replace(vacios, np.nan)
print("\nNaN después de convertir:", inq.isna().sum().sum())

# --- 5. Duplicados
print("\n--- 5. Duplicados")
print("duplicados exactos:", inq.duplicated().sum())

sin_copias = inq.drop_duplicates()
repetidos = sin_copias[sin_copias.duplicated("id_inquilino", keep=False)]
print("id repetidos con datos distintos:", repetidos["id_inquilino"].nunique())
print("filas con esos id:", len(repetidos))
print(repetidos.sort_values("id_inquilino").head(6))

# ============================================================
# B. Limpieza
# ============================================================

# --- 6. Textos inconsistentes
print("\n--- 6. Textos inconsistentes")
for col in cols_texto:
    if col != "presupuesto_renta":
        print(col, "→", inq[col].dropna().unique().tolist())
acentos = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u"}
categoricas = [c for c in cols_texto if c != "presupuesto_renta"]

unicos_antes = inq[categoricas].nunique()
for col in categoricas:
    inq[col] = inq[col].str.replace("√±", "ñ").str.strip().str.lower()
    for con, sin in acentos.items():
        inq[col] = inq[col].str.replace(con, sin)

comparacion = pd.DataFrame({"antes": unicos_antes, "después": inq[categoricas].nunique()})
print(comparacion)
print(inq["horario"].value_counts())

# --- 7. Valores fuera de catálogo
print("\n--- 7. Valores fuera de catálogo")
validos = {
    "horario": ["mañana", "noche"],
    "ritmo": ["madrugador", "nocturno"],
    "nivel_educativo": ["primaria", "secundaria", "universitaria"],
    "mascotas": ["con mascotas", "sin mascotas"],
    "comida": ["cocinar", "pedir comida"],
    "orden": ["ordenada", "relajada"],
    "musica_tipo": ["reggaeton", "pop", "rock", "clasica"],
    "plan_perfecto": ["casa", "salir"],
}
for col in categoricas:
    if col not in validos:
        validos[col] = ["si", "no"]

for col in categoricas:
    sobra = inq[col].dropna()
    sobra = sobra[~sobra.isin(validos[col])]
    if len(sobra) > 0:
        print(col, sobra.value_counts().to_dict())
inq["musica_tipo"] = inq["musica_tipo"].replace({"regueton": "reggaeton", "salsa": np.nan})
inq["nivel_educativo"] = inq["nivel_educativo"].replace({"maestria": "universitaria"})

# comprobar que ya no sobra nada
for col in categoricas:
    print(col, inq[col].dropna().isin(validos[col]).all())

# --- 8. Presupuesto como número
print("\n--- 8. Presupuesto como número")
renta = inq["presupuesto_renta"].astype(str)
con_signos = renta.str.contains("$", regex=False) | renta.str.contains(",", regex=False)
print("escritos con $ o comas:", con_signos.sum())
print(renta[con_signos].head().tolist())

inq["presupuesto_renta"] = pd.to_numeric(renta.str.replace("$", "", regex=False)
                                              .str.replace(",", "", regex=False), errors="coerce")
print(inq["presupuesto_renta"].dtype, "| NaN:", inq["presupuesto_renta"].isna().sum())

# --- 9. Atípicos e imposibles
print("\n--- 9. Atípicos e imposibles")
mala_edad = (inq["edad"] < 18) | (inq["edad"] > 70)
mal_sueno = (inq["horas_sueno"] < 3) | (inq["horas_sueno"] > 12)
print("edades imposibles:", mala_edad.sum(), sorted(inq.loc[mala_edad, "edad"].unique()))
print("horas de sueño imposibles:", mal_sueno.sum(), sorted(inq.loc[mal_sueno, "horas_sueno"].unique()))

renta = inq["presupuesto_renta"]
Q1 = renta.quantile(0.25)
Q3 = renta.quantile(0.75)
RIC = Q3 - Q1
print(f"\nQ1={Q1:.0f}  Q3={Q3:.0f}  IQR={RIC:.0f}")

inf_15, sup_15 = Q1 - 1.5 * RIC, Q3 + 1.5 * RIC
inf_3, sup_3 = Q1 - 3 * RIC, Q3 + 3 * RIC
atipicos = (renta < inf_15) | (renta > sup_15)
extremos = (renta < inf_3) | (renta > sup_3)
print(f"1.5×IQR [{inf_15:.0f}, {sup_15:.0f}] → {atipicos.sum()} atípicos")
print(f"3×IQR   [{inf_3:.0f}, {sup_3:.0f}] → {extremos.sum()} extremos")
print(renta[extremos].value_counts().sort_index())
fig, (izq, der) = plt.subplots(1, 2, figsize=(11, 3.8))
sns.boxplot(x=renta.dropna(), color=relleno, linecolor=color1, ax=izq)
izq.set_title("Presupuesto original")
izq.set_xlabel("Presupuesto de renta ($)")
sns.boxplot(x=renta[~extremos].dropna(), color=relleno, linecolor=color1, ax=der)
der.set_title("Presupuesto sin extremos")
der.set_xlabel("Presupuesto de renta ($)")
plt.tight_layout()
guardar("p09")
inq.loc[mala_edad, "edad"] = np.nan
inq.loc[mal_sueno, "horas_sueno"] = np.nan
inq.loc[extremos, "presupuesto_renta"] = np.nan
print("atípicos que se quedan:", (atipicos & ~extremos).sum())
print(inq[["edad", "horas_sueno", "presupuesto_renta"]].describe().round(2))

# --- 10. Duplicados e imputación
print("\n--- 10. Duplicados e imputación")
antes = len(inq)
inq = inq.drop_duplicates()
print("quité", antes - len(inq), "duplicados exactos")
antes = len(inq)
inq = inq.drop_duplicates(subset="id_inquilino", keep="first")
print("quité", antes - len(inq), "id repetidos")
print("filas que quedan:", len(inq))

numericas = ["edad", "presupuesto_renta", "horas_sueno"]
print("\nNaN antes de imputar:", inq.isna().sum().sum())
for col in numericas:
    print(col, "mediana =", inq[col].median())
    inq[col] = inq[col].fillna(inq[col].median())
for col in categoricas:
    inq[col] = inq[col].fillna(inq[col].mode()[0])

inq = inq.reset_index(drop=True)
print("NaN después:", inq.isna().sum().sum())
print(inq.shape)

# ============================================================
# C. Análisis univariado
# ============================================================

# --- 11. Hábitos
print("\n--- 11. Hábitos")
total = len(inq)
fuma = (inq["fumador"] == "si").sum() / total * 100
mascota = (inq["mascotas"] == "con mascotas").sum() / total * 100
casa = (inq["plan_perfecto"] == "casa").sum() / total * 100
print(f"fuma: {fuma:.2f}%")
print(f"tiene mascotas: {mascota:.2f}%")
print(f"prefiere quedarse en casa: {casa:.2f}%")

# --- 12. Música
print("\n--- 12. Música")
generos = inq["musica_tipo"].value_counts()
generos_pct = (generos / total * 100).round(2)
print(pd.concat([generos, generos_pct], axis=1, keys=["personas", "%"]))

fig, ax = plt.subplots()
barras = ax.bar(generos.index, generos.values, color=color1, width=0.6)
ax.bar_label(barras, labels=[f"{x}%" for x in generos_pct], padding=3)
ax.margins(y=0.12)
ax.set_title("¿Qué música escuchan los inquilinos?")
ax.set_xlabel("Género musical")
ax.set_ylabel("Personas")
guardar("p12")

# --- 13. Nivel educativo
print("\n--- 13. Nivel educativo")
niveles = ["primaria", "secundaria", "universitaria"]
escolaridad = inq["nivel_educativo"].value_counts()[niveles]
escolaridad_pct = (escolaridad / total * 100).round(2)
print(pd.concat([escolaridad, escolaridad_pct], axis=1, keys=["personas", "%"]))

fig, ax = plt.subplots()
barras = ax.barh(niveles, escolaridad.values, color=color1, height=0.55)
ax.bar_label(barras, labels=[f"{n:,} ({p}%)" for n, p in zip(escolaridad, escolaridad_pct)], padding=4)
ax.margins(x=0.2)
ax.set_title("Nivel educativo de los inquilinos")
ax.set_xlabel("Personas")
ax.set_ylabel("Nivel educativo")
guardar("p13")

# --- 14. Estadísticos de las numéricas
print("\n--- 14. Estadísticos de las numéricas")
resumen_num = pd.DataFrame({
    "media": inq[numericas].mean(),
    "mediana": inq[numericas].median(),
    "desv_est": inq[numericas].std(),
    "min": inq[numericas].min(),
    "max": inq[numericas].max(),
    "asimetria": inq[numericas].skew(),
}).round(2)
print(resumen_num)

nombres_eje = ["Edad (años)", "Presupuesto de renta ($)", "Horas de sueño"]
fig, ejes = plt.subplots(1, 3, figsize=(13, 4))
for ax, col, nombre in zip(ejes, numericas, nombres_eje):
    ax.hist(inq[col], bins=30, color=color1, edgecolor="white")
    ax.axvline(inq[col].mean(), color=color2, lw=2, label="media")
    ax.axvline(inq[col].median(), color="black", ls="--", label="mediana")
    ax.set_title(f"Distribución de {col}")
    ax.set_xlabel(nombre)
    ax.set_ylabel("Frecuencia")
    ax.legend(frameon=False)
plt.tight_layout()
guardar("p14")

# --- 15. Grupos de edad
print("\n--- 15. Grupos de edad")
inq["rango_edad"] = pd.cut(inq["edad"], bins=[17, 25, 35, 50, 70],
                           labels=["18-25", "26-35", "36-50", "51-70"])
por_rango = inq["rango_edad"].value_counts().sort_index()
por_rango_pct = (por_rango / total * 100).round(2)
print(pd.concat([por_rango, por_rango_pct], axis=1, keys=["personas", "%"]))

fig, ax = plt.subplots()
barras = ax.bar(por_rango.index.astype(str), por_rango.values, color=color1, width=0.6)
ax.bar_label(barras, labels=[f"{x}%" for x in por_rango_pct], padding=3)
ax.margins(y=0.12)
ax.set_title("Inquilinos por rango de edad")
ax.set_xlabel("Rango de edad (años)")
ax.set_ylabel("Personas")
guardar("p15")

# ============================================================
# D. Análisis bivariado
# ============================================================

# --- 16. Ritmo y tabaco
print("\n--- 16. Ritmo y tabaco")
ritmo_fuma = pd.crosstab(inq["ritmo"], inq["fumador"], normalize="index").mul(100).round(2)
print(ritmo_fuma)

fig, ax = plt.subplots(figsize=(7, 4))
ritmo_fuma.plot(kind="barh", stacked=True, color=[relleno, color1], ax=ax, edgecolor="white")
ax.set_title("Fumadores según el ritmo de vida")
ax.set_xlabel("Porcentaje (%)")
ax.set_ylabel("Ritmo")
ax.legend(title="¿Fuma?", frameon=False, bbox_to_anchor=(1, 1))
plt.tight_layout()
guardar("p16")

# --- 17. Presupuesto y escolaridad
print("\n--- 17. Presupuesto y escolaridad")
renta_escolaridad = inq.groupby("nivel_educativo")["presupuesto_renta"].agg(["mean", "median"]).round(2)
print(renta_escolaridad)

fig, ax = plt.subplots()
sns.boxplot(data=inq, x="nivel_educativo", y="presupuesto_renta", order=niveles,
            color=relleno, linecolor=color1, width=0.5, ax=ax)
ax.set_title("Presupuesto de renta según escolaridad")
ax.set_xlabel("Nivel educativo")
ax.set_ylabel("Presupuesto de renta ($)")
guardar("p17")

# --- 18. Sueño y ritmo
print("\n--- 18. Sueño y ritmo")
print(inq.groupby("ritmo")["horas_sueno"].agg(["mean", "median", "std"]).round(2))

fig, ax = plt.subplots()
sns.violinplot(data=inq, x="ritmo", y="horas_sueno", hue="ritmo", legend=False,
               order=["madrugador", "nocturno"], palette={"madrugador": color1, "nocturno": color2}, inner="quartile", ax=ax)
ax.set_title("Horas de sueño de madrugadores y nocturnos")
ax.set_xlabel("Ritmo")
ax.set_ylabel("Horas de sueño")
guardar("p18")

# --- 19. Probabilidad condicional
print("\n--- 19. Probabilidad condicional")
print(pd.crosstab(inq["instrumento"], inq["musica_alta"], normalize="index").mul(100).round(2))

tocan = inq[inq["instrumento"] == "si"]
no_tocan = inq[inq["instrumento"] == "no"]
p_si = (tocan["musica_alta"] == "si").mean()
p_no = (no_tocan["musica_alta"] == "si").mean()
print(f"P(música alta | instrumento) = {p_si:.4f}")
print(f"P(música alta | sin instrumento) = {p_no:.4f}")
print(f"P(música alta) = {(inq['musica_alta'] == 'si').mean():.4f}")

# ============================================================
# E. Correlación
# ============================================================

# --- 20. Correlación entre variables numéricas
print("\n--- 20. Correlación entre variables numéricas")
matriz = inq[numericas].corr().round(3)
print(matriz)

fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(matriz, annot=True, fmt=".3f", cmap="RdBu_r", vmin=-1, vmax=1,
            linewidths=2, linecolor="white", cbar_kws={"label": "r de Pearson"}, ax=ax)
ax.set_title("Correlación entre variables numéricas")
ax.set_xlabel("Variable")
ax.set_ylabel("Variable")
guardar("p20")

# ============================================================
# Resumen
# ============================================================
datos_resumen = [
    ("Filas al inicio", len(inq_original)),
    ("Filas al final", len(inq)),
    ("NaN al final", int(inq.isna().sum().sum())),
    ("Fumadores", f"{fuma:.2f} %"),
    ("Género más escuchado", f"{generos.index[0]} ({generos_pct.iloc[0]} %)"),
    ("Presupuesto mediano", f"${inq['presupuesto_renta'].median():,.0f}"),
    ("Edad promedio", f"{inq['edad'].mean():.1f} años"),
]
for dato, valor in datos_resumen:
    print(f"{dato}: {valor}")


# --- 21. ¿Cuántos inquilinos cumplen con lo que busco en un compañero?
print("\n--- 21. Mi compañero de departamento ideal")
condiciones = [
    ("No fuma", inq["fumador"] == "no"),
    ("Además es ordenado", inq["orden"] == "ordenada"),
    ("Además no pone música alta", inq["musica_alta"] == "no"),
]
cumple = pd.Series(True, index=inq.index)
pasos = [("Todos", len(inq))]
for nombre, condicion in condiciones:
    cumple = cumple & condicion  # solo siguen quienes cumplen todo lo anterior
    pasos.append((nombre, int(cumple.sum())))

print("| Filtro | Personas | % del total |")
print("|---|---|---|")
for nombre, n in pasos:
    print(f"| {nombre} | {n:,} | {n / len(inq) * 100:.2f} % |")

fig, ax = plt.subplots()
etiquetas = [nombre for nombre, _ in pasos]
personas = [n for _, n in pasos]
barras = ax.barh(etiquetas, personas, color=[relleno] * (len(pasos) - 1) + [color2], height=0.6)
ax.bar_label(barras, labels=[f"{n:,} ({n / len(inq) * 100:.1f}%)" for n in personas], padding=4)
ax.invert_yaxis()
ax.margins(x=0.2)
ax.set_title("¿Cuántos quedan al buscar a mi compañero ideal?")
ax.set_xlabel("Personas")
guardar("p21")

# Mis dos predicciones antes de ver los datos
musicos_ruidosos = (inq["instrumento"] == "si") & (inq["musica_alta"] == "si")
nocturno = inq["ritmo"] == "nocturno"
print("\nPredicción 1: quien toca un instrumento y pone música alta es más nocturno")
print(f"  nocturnos en ese grupo: {nocturno[musicos_ruidosos].mean() * 100:.2f} %")
print(f"  nocturnos en el resto:  {nocturno[~musicos_ruidosos].mean() * 100:.2f} %")

print("\nPredicción 2: quien tiene mascotas cuenta con menos presupuesto de renta")
print(inq.groupby("mascotas")["presupuesto_renta"].agg(["median", "mean"]).round(2))
