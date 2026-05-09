import streamlit as st
import pandas as pd
import numpy as np
import firebase_admin
from firebase_admin import credentials, db

# --- 1. CONFIGURACIÓN DE FIREBASE ---
if not firebase_admin._apps:
    # Corregido: Ahora busca 'llave.json' para que no te dé error
    cred = credentials.Certificate('llave.json')
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://hidroponia-476ac-default-rtdb.firebaseio.com/'
    })

# Referencias a la base de datos
ref_sensores = db.reference('/Sensores')
ref_plantas = db.reference('/Plantas')
ref_config = db.reference('/Configuracion')

# --- 2. CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Nexo Verde", page_icon="🌿", layout="wide")

# Inicializar la memoria de la sesión para las plantas
if 'datos_plantas' not in st.session_state:
    st.session_state.datos_plantas = []

# Título Principal
st.markdown("<h1 style='text-align: center; color: #2E7D32;'>🌿 NEXO VERDE</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Monitoreo Hidropónico Inteligente y Automatizado</p>", unsafe_allow_html=True)
st.divider()

# --- 3. BARRA LATERAL (REGISTRO Y CONTROL) ---
st.sidebar.header("👤 Registro de Usuario")
nombre_u = st.sidebar.text_input("Nombre")
correo_u = st.sidebar.text_input("Correo electrónico")
if st.sidebar.button("Registrarme"):
    if nombre_u and correo_u:
        db.reference('/Usuarios').push({'nombre': nombre_u, 'correo': correo_u})
        st.sidebar.success(f"¡Bienvenido, {nombre_u}!")
    else:
        st.sidebar.error("Por favor llena todos los campos")

# --- 4. GESTIÓN DE PLANTAS Y CÁLCULO DE MEDIAS ---
st.header("📋 Panel de Cultivos")
with st.container():
    c1, c2 = st.columns(2)
    with c1:
        n_planta = st.text_input("Nombre de la planta (ej. Albahaca)")
        ph_req = st.number_input("PH Ideal", 0.0, 14.0, 6.5)
    with c2:
        litros_req = st.number_input("Litros estimados necesarios", min_value=0.0, step=0.1)
        temp_req = st.number_input("Temperatura Ideal (°C)", 10.0, 40.0, 24.0)

    if st.button("Guardar en Nexo Verde"):
        if n_planta:
            nueva_p = {'nombre': n_planta, 'ph': ph_req, 'litros': litros_req, 'temp': temp_req}
            ref_plantas.push(nueva_p)
            st.session_state.datos_plantas.append(nueva_p)
            st.success(f"Planta '{n_planta}' añadida correctamente.")

# Sección de Medias Inteligentes
if st.session_state.datos_plantas:
    df = pd.DataFrame(st.session_state.datos_plantas)
    m_ph = df['ph'].mean()
    m_litros = df['litros'].mean()
    m_temp = df['temp'].mean()

    st.subheader("🎯 Punto de Equilibrio del Sistema")
    st.write(f"Basado en tus {len(df)} plantas, estos son los promedios ideales:")

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Media pH", f"{m_ph:.1f}")
    col_m2.metric("Media Agua", f"{m_litros:.1f} L")
    col_m3.metric("Media Temp", f"{m_temp:.1f} °C")

    # Enviamos los objetivos al Arduino
    ref_config.update({'ph_obj': m_ph, 'temp_obj': m_temp, 'litros_obj': m_litros})

st.divider()

# --- 5. ESTADÍSTICAS EN TIEMPO REAL (DATOS DEL ESP32) ---
st.header("📊 Monitoreo de Sensores")

datos_real = ref_sensores.get()
if datos_real:
    v_ph = datos_real.get('pH', 0.0)
    v_temp = datos_real.get('Temperatura', 0.0)
    v_agua = datos_real.get('NivelAgua', 0)
else:
    v_ph, v_temp, v_agua = 0.0, 0.0, 0

m1, m2, m3 = st.columns(3)
m1.metric("PH Actual", f"{v_ph}")
m2.metric("Temperatura", f"{v_temp} °C")
m3.metric("Nivel de Agua", f"{v_agua}%")

if v_agua < 15:
    st.error(f"⚠️ ¡ATENCIÓN! El nivel de agua está al {v_agua}%.")

st.divider()

# --- 6. GUÍA VISUAL (CANVA) ---
st.header("📖 Guía de Injerto y Procedimiento")
try:
    st.image("guia_injerto.png", use_container_width=True)
except:
    st.info("Para visualizar tu diseño de Canva, guarda la imagen como 'guia_injerto.png' en la carpeta del proyecto.")