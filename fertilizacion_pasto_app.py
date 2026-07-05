"""
Aplicación web interactiva para calcular requerimientos de fertilización
de cultivos de pasto, basado en análisis de suelo.

Cómo ejecutarla:
    1. Instalar Streamlit:  pip install streamlit
    2. Ejecutar:             streamlit run fertilizacion_pasto_app.py
    3. Se abrirá automáticamente en el navegador (http://localhost:8501)
"""

import streamlit as st

# ---------------------------------------------------------
# CONFIGURACIÓN DE LA PÁGINA
# ---------------------------------------------------------
st.set_page_config(page_title="Calculadora de Fertilización de Pasto", page_icon="🌱")

st.title("🌱 Calculadora de Fertilización para Pasto")
st.write(
    "Ingresa los datos de tu análisis de suelo y del cultivo para obtener "
    "la recomendación de fertilización (N-P-K)."
)

# ---------------------------------------------------------
# BASE DE DATOS SIMPLE: requerimientos típicos por tipo de pasto (kg/ha)
# (Valores de referencia general; ajustables según tu región)
# ---------------------------------------------------------
requerimientos_pasto = {
    "Brachiaria":    {"N": 100, "P2O5": 40, "K2O": 60},
    "Kikuyo":        {"N": 150, "P2O5": 50, "K2O": 80},
    "Estrella":      {"N": 120, "P2O5": 45, "K2O": 70},
    "Guinea":        {"N": 130, "P2O5": 50, "K2O": 75},
    "Pasto Elefante":{"N": 180, "P2O5": 60, "K2O": 90},
}

# Composición de fertilizantes comerciales comunes (% de nutriente)
fertilizantes = {
    "Urea (46% N)": {"N": 46, "P2O5": 0, "K2O": 0},
    "DAP (18-46-0)": {"N": 18, "P2O5": 46, "K2O": 0},
    "Cloruro de Potasio - KCl (0-0-60)": {"N": 0, "P2O5": 0, "K2O": 60},
    "15-15-15 (triple 15)": {"N": 15, "P2O5": 15, "K2O": 15},
}

# ---------------------------------------------------------
# ENTRADAS DEL USUARIO (barra lateral)
# ---------------------------------------------------------
st.sidebar.header("📋 Datos de entrada")

area_ha = st.sidebar.number_input("Área del cultivo (hectáreas)", min_value=0.1, value=1.0, step=0.1)

tipo_pasto = st.sidebar.selectbox("Tipo de pasto", list(requerimientos_pasto.keys()))

st.sidebar.subheader("Análisis de suelo actual (kg/ha disponibles)")
n_suelo = st.sidebar.number_input("Nitrógeno (N) en el suelo", min_value=0.0, value=20.0)
p_suelo = st.sidebar.number_input("Fósforo (P2O5) en el suelo", min_value=0.0, value=10.0)
k_suelo = st.sidebar.number_input("Potasio (K2O) en el suelo", min_value=0.0, value=15.0)

fertilizante_n = st.sidebar.selectbox("Fuente de Nitrógeno", 
                                        [f for f in fertilizantes if fertilizantes[f]["N"] > 0])
fertilizante_p = st.sidebar.selectbox("Fuente de Fósforo", 
                                        [f for f in fertilizantes if fertilizantes[f]["P2O5"] > 0])
fertilizante_k = st.sidebar.selectbox("Fuente de Potasio", 
                                        [f for f in fertilizantes if fertilizantes[f]["K2O"] > 0])

# ---------------------------------------------------------
# CÁLCULO
# ---------------------------------------------------------
req = requerimientos_pasto[tipo_pasto]

# Déficit de nutrientes (lo que falta aportar vía fertilizante)
deficit_n = max(req["N"] - n_suelo, 0)
deficit_p = max(req["P2O5"] - p_suelo, 0)
deficit_k = max(req["K2O"] - k_suelo, 0)

# Conversión a kg de fertilizante comercial por hectárea
kg_fert_n = deficit_n / (fertilizantes[fertilizante_n]["N"] / 100) if deficit_n > 0 else 0
kg_fert_p = deficit_p / (fertilizantes[fertilizante_p]["P2O5"] / 100) if deficit_p > 0 else 0
kg_fert_k = deficit_k / (fertilizantes[fertilizante_k]["K2O"] / 100) if deficit_k > 0 else 0

# Totales para el área completa
total_n = kg_fert_n * area_ha
total_p = kg_fert_p * area_ha
total_k = kg_fert_k * area_ha

# ---------------------------------------------------------
# RESULTADOS
# ---------------------------------------------------------
st.header("📊 Resultado de la recomendación")

col1, col2, col3 = st.columns(3)
col1.metric("Nitrógeno requerido", f"{deficit_n:.1f} kg/ha")
col2.metric("Fósforo requerido", f"{deficit_p:.1f} kg/ha")
col3.metric("Potasio requerido", f"{deficit_k:.1f} kg/ha")

st.subheader("Cantidad de fertilizante comercial a aplicar")

st.write(f"**{fertilizante_n}**: {kg_fert_n:.1f} kg/ha  →  **{total_n:.1f} kg** para {area_ha} ha")
st.write(f"**{fertilizante_p}**: {kg_fert_p:.1f} kg/ha  →  **{total_p:.1f} kg** para {area_ha} ha")
st.write(f"**{fertilizante_k}**: {kg_fert_k:.1f} kg/ha  →  **{total_k:.1f} kg** para {area_ha} ha")

st.info(
    "⚠️ Estos valores son estimaciones basadas en requerimientos generales. "
    "Para recomendaciones precisas, ajusta los requerimientos del cultivo "
    "con los resultados exactos de tu laboratorio de suelos."
)

# ---------------------------------------------------------
# GRÁFICO SIMPLE DE COMPARACIÓN
# ---------------------------------------------------------
import pandas as pd

data = pd.DataFrame({
    "Nutriente": ["N", "P2O5", "K2O"],
    "Disponible en suelo": [n_suelo, p_suelo, k_suelo],
    "Requerido por el cultivo": [req["N"], req["P2O5"], req["K2O"]],
})

st.subheader("📈 Comparación: suelo actual vs. requerimiento")
st.bar_chart(data.set_index("Nutriente"))
