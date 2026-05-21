import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
import base64
import altair as alt
import unicodedata
from datetime import datetime, timedelta
import calendar
from google import genai

# ==========================================
# 1. CONFIGURACIÓN Y ESTÉTICA (FOUND OS)
# ==========================================
st.set_page_config(page_title=st.secrets.get("APP_TITLE", "Found Operating Systems"), layout="wide", page_icon=st.secrets.get("PAGE_ICON", "icono.png"), initial_sidebar_state="expanded")

SOCIOS = st.secrets.get("SOCIOS", ["Alvaro", "Rodrigo"])

def limpiar_especialidad(texto):
    if not texto or pd.isna(texto): return ""
    return ''.join(c for c in unicodedata.normalize('NFD', str(texto).strip()) if unicodedata.category(c) != 'Mn').capitalize()

def get_image_base64(path):
    if not path:
        return None
    if path.startswith("http://") or path.startswith("https://"):
        return path
    try:
        with open(path, "rb") as f: return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
    except: return None

# CSS Estilo Found OS (Minimalista, Técnico, Estilo Palantir - Premium Edition)
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Inter:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] { 
        font-size: 13px !important; 
        font-family: 'Outfit', 'Inter', 'Segoe UI', sans-serif !important; 
        background-color: #070B14; 
    }
    
    /* BRANDING HEADER - ESTILO PALANTIR */
    .header-container { display: flex; align-items: center; padding: 25px 0; gap: 20px; border-bottom: 1px solid #1e293b; margin-bottom: 25px; }
    
    /* Animación del logotipo */
    @keyframes pulse-branding {
        0% { filter: drop-shadow(0 0 2px rgba(255, 179, 0, 0.15)); }
        50% { filter: drop-shadow(0 0 10px rgba(255, 179, 0, 0.45)); }
        100% { filter: drop-shadow(0 0 2px rgba(255, 179, 0, 0.15)); }
    }
    .header-logo { 
        height: 60px; 
        width: auto; 
        object-fit: contain; 
        animation: pulse-branding 4s infinite ease-in-out;
    }
    
    .header-divider { width: 2px; height: 50px; background-color: #1e293b; margin: 0 10px; }
    .header-title-box { display: flex; flex-direction: column; justify-content: center;}
    .header-title { color: #ffffff !important; font-size: 34px !important; font-weight: 800; letter-spacing: -1px; margin:0; line-height: 1.1; }
    .header-subtitle { color: #FFB300; font-family: 'Courier New', monospace; font-size: 13px; letter-spacing: 4px; font-weight: bold; margin-top: 4px;}
    
    /* Tarjetas Métricas con Glassmorphism y Micro-animaciones */
    .metric-card { 
        background-color: #0d1424; 
        padding: 18px; 
        border-radius: 6px; 
        text-align: center; 
        border-top: 3px solid #FFB300; 
        border: 1px solid #1e293b; 
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 20px rgba(255, 179, 0, 0.15);
        border-color: #FFB300;
        border-top-width: 4px;
    }
    
    .metric-card h4 { margin-bottom: 5px; color: #cbd5e1; font-weight: 600; font-size: 14px; }
    .metric-card h2 { margin-top: 0; margin-bottom: 5px; font-size: 28px; }
    
    /* Cajas VDC interactivas */
    .vdc-framework-box { 
        border: 1px solid #1e293b; 
        background-color: #0d1424; 
        padding: 15px; 
        text-align: center; 
        border-radius: 6px; 
        margin-bottom: 5px; 
        transition: all 0.2s ease-in-out;
    }
    .vdc-framework-box:hover {
        border-color: #FFB300;
        background-color: #111b30;
    }
    
    .vdc-framework-title { font-weight: bold; font-family: monospace; margin-bottom: 8px; font-size: 14px; }
    .vdc-arrow { text-align: center; font-size: 20px; color: #94a3b8; margin-bottom: 5px; }
    
    button[data-baseweb="accordion"] div { font-family: 'Courier New', monospace !important; font-size: 13px !important; color: #cbd5e1 !important; white-space: pre !important;}
    
    .proj-label { color: #FFB300; font-family: monospace; font-weight: bold; font-size: 11px; text-transform: uppercase; margin-top: 15px; margin-bottom: 8px; border-bottom: 1px solid #1e293b; padding-bottom: 4px; letter-spacing: 1px; }
    .tag-user-a { background-color: #1e3a8a; color: #bfdbfe; padding: 2px 8px; border-radius: 2px; font-size: 10px; font-weight: bold; font-family: monospace; }
    .tag-user-r { background-color: #14532d; color: #bbf7d0; padding: 2px 8px; border-radius: 2px; font-size: 10px; font-weight: bold; font-family: monospace; }
    
    .vdc-hub-title { color: #FFB300; font-family: 'Courier New', monospace; font-weight: bold; border-left: 3px solid #FFB300; padding-left: 15px; text-transform: uppercase; }
    
    /* CALENDARIO TÉCNICO */
    .calendar-container { display: grid; grid-template-columns: repeat(7, 1fr); gap: 5px; margin-top: 20px; }
    .calendar-header-day { text-align: center; font-weight: bold; color: #FFB300; padding: 10px 0; border-bottom: 1px solid #1e293b; font-family: monospace; text-transform: uppercase; }
    .calendar-cell { min-height: 120px; border: 1px solid #1e293b; border-radius: 6px; padding: 8px; background-color: #0d1424; transition: border-color 0.2s ease; }
    .calendar-cell:hover { border-color: #FFB300; }
    .calendar-cell.today { border-color: #FFB300; background-color: rgba(255, 179, 0, 0.05); }
    .calendar-cell-date { font-weight: bold; color: #94a3b8; text-align: right; font-family: monospace; margin-bottom: 8px; }
    .cal-task-item { font-size: 10px; padding: 4px 6px; margin-bottom: 4px; border-radius: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-weight: 600; }
    
    /* Estilo premium para botones secundarios/estándar de Streamlit */
    .stButton>button[kind="secondary"], .stButton>button:not([kind="primary"]) {
        background: linear-gradient(135deg, #070B14 0%, #0d1424 100%) !important;
        color: #cbd5e1 !important;
        border: 1px solid #1e293b !important;
        border-radius: 4px !important;
        padding: 6px 16px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: 0.5px !important;
        transition: all 0.25s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    }
    .stButton>button[kind="secondary"]:hover, .stButton>button:not([kind="primary"]):hover {
        background: linear-gradient(135deg, #FFB300 0%, #008b9a 100%) !important;
        color: #070B14 !important;
        border-color: #FFB300 !important;
        box-shadow: 0 0 15px rgba(255, 179, 0, 0.4) !important;
        transform: scale(1.02);
    }
    .stButton>button[kind="secondary"]:active, .stButton>button:not([kind="primary"]):active {
        transform: scale(0.98);
    }
    
    /* Estilo premium destacado para el botón primario de Sincronizar (Rojo original) */
    .stButton>button[kind="primary"] {
        background: linear-gradient(135deg, #FF1744 0%, #D50000 100%) !important;
        color: #ffffff !important;
        border: 1px solid #FF1744 !important;
        border-radius: 4px !important;
        padding: 8px 16px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 800 !important;
        letter-spacing: 1px !important;
        transition: all 0.25s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
        box-shadow: 0 4px 6px rgba(213, 0, 0, 0.2) !important;
    }
    .stButton>button[kind="primary"]:hover {
        background: linear-gradient(135deg, #FF5252 0%, #FF1744 100%) !important;
        color: #ffffff !important;
        border-color: #FF5252 !important;
        box-shadow: 0 0 18px rgba(255, 23, 68, 0.55) !important;
        transform: scale(1.02);
    }
    .stButton>button[kind="primary"]:active {
        transform: scale(0.98);
    }
    </style>
    """, unsafe_allow_html=True)

# Listas de Estados 
status_proyectos = ["🟡 Planificación", "🔵 En Proceso", "🟢 Completado"]
status_tasks = ["🟡 Planificado", "🔵 En Proceso", "⚪ En espera", "🟢 Completado a tiempo", "🔴 Completado con retraso"]

# ==========================================
# 1.5. SISTEMA DE AUTENTICACIÓN (MARCA BLANCA SEGURA)
# ==========================================
password_configurado = st.secrets.get("APP_PASSWORD", "")
if not password_configurado:
    # Soporte por si se pegó al final del TOML bajo la sección [connections.gsheets]
    try:
        password_configurado = st.secrets.get("connections", {}).get("gsheets", {}).get("APP_PASSWORD", "")
    except:
        pass

if password_configurado:
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
        
    if not st.session_state.authenticated:
        # Renderizar formulario de login elegante estilo Found OS
        c_space1, c_login, c_space2 = st.columns([1.5, 2, 1.5])
        with c_login:
            st.markdown("<br><br><br>", unsafe_allow_html=True)
            app_title = st.secrets.get("APP_TITLE", "Found Operating Systems")
            logo_src = get_image_base64(st.secrets.get("LOGO_IMAGE", "Logo2.png"))
            logo_html = f'<img src="{logo_src}" style="max-height: 80px; display: block; margin: 0 auto 15px auto;" class="header-logo">' if logo_src else ""
            
            st.markdown(f"""
                <div style="background: rgba(10, 15, 28, 0.85); border: 1px solid #1e293b; border-radius: 12px; padding: 35px 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); text-align: center; font-family: 'Outfit', sans-serif;">
                    {logo_html}
                    <h2 style="color: #ffffff; font-weight: 800; font-family: 'Outfit', sans-serif; letter-spacing: 1.5px; margin-bottom: 5px; font-size: 24px;">{app_title}</h2>
                    <p style="color: #FFB300; font-size: 13px; font-family: 'Inter', sans-serif; font-weight: 600; letter-spacing: 1.5px; margin-bottom: 15px; text-transform: uppercase;">The VDC Software</p>
                    <p style="color: #64748b; font-size: 11px; font-family: 'Inter', sans-serif; letter-spacing: 2px; margin-bottom: 5px;">ACCESO AUTORIZADO</p>
                </div>
            """, unsafe_allow_html=True)
            
            with st.form("form_login"):
                p_in = st.text_input("Contraseña de Acceso:", type="password", placeholder="Ingrese su contraseña")
                submit_btn = st.form_submit_button("INGRESAR AL SISTEMA", use_container_width=True)
                
                if submit_btn:
                    if p_in == password_configurado:
                        st.session_state.authenticated = True
                        st.success("Acceso concedido.")
                        st.rerun()
                    else:
                        st.error("Contraseña incorrecta. Por favor intente de nuevo.")
                        
        st.stop()

# ==========================================
# 2. MOTOR DE BASE DE DATOS
# ==========================================
try:
    conn = st.connection("gsheets", type=GSheetsConnection)
    sheet_url = st.secrets.get("GSHEETS_URL", "")
    nube_ok = True if sheet_url else False
except: nube_ok = False

cols_proy = ['Nombre', 'Encargado', 'Ubicación', 'Estado', 'Inicio', 'Fin', 'Notas', 'Color', 'Cliente', 'Presupuesto', 'Utilidades', 'GG_Presupuesto', 'Archivado', 'Metodologia', 'Division']
cols_tasks = ['Proyecto', 'Partida', 'Orden', 'Tarea', 'Especialidad', 'Contratista', 'Estado', 'Inicio', 'Fin', 'Causa_Cumplimiento', 'Culpa_Contratista', 'Permitir_Cruce', 'Dependencia', 'Notas']
cols_maestro = ['ID_Contratista', 'Especialidad', 'Ubicación_Base', 'Notas']
cols_hist = ['ID_Contratista', 'Estado', 'Responsable']
cols_gg = ['Proyecto', 'Fecha', 'Responsable', 'Concepto', 'Monto']
cols_todo = ['ID', 'Proyecto', 'Categoria', 'Tarea', 'Responsable', 'Check']
cols_pagos = ['ID', 'Proyecto', 'Partida', 'Contratista', 'Fecha', 'Monto', 'Tipo', 'Notas'] 
cols_p_info = ['Proyecto', 'Nombre_Partida', 'Monto_Pactado']
cols_ingresos = ['ID', 'Fecha', 'Proyecto', 'Socio', 'Categoria', 'Monto', 'Notas']
cols_mat = ['ID', 'Proyecto', 'Material', 'Cantidad', 'Unidad', 'Ppto_Estimado', 'Ppto_Real', 'Proveedor']

# SCHEMA VDC METRICS
cols_pop = ['Proyecto', 'Obj_Cliente', 'Obj_Proyecto', 'Prod_Fun', 'Prod_For', 'Prod_Beh', 'Org_Fun', 'Org_For', 'Org_Beh', 'Proc_Fun', 'Proc_For', 'Proc_Beh']
cols_met_cfg = ['ID_Metrica', 'Proyecto', 'Pilar', 'Clasificacion', 'Descripcion', 'Nombre', 'Condicion', 'Meta', 'Tolerancia', 'Unidad', 'Fuente']
cols_met_log = ['ID_Log', 'ID_Metrica', 'Fecha', 'Instancia', 'Valor', 'Notas']

def cargar_tabla(pestaña, columnas):
    if nube_ok and sheet_url:
        try:
            df = conn.read(spreadsheet=sheet_url, worksheet=pestaña, ttl=10)
            if df is None or df.empty:
                # Si una de las tablas clave viene vacía, levantamos la bandera de alerta para evitar sobreescritura accidental
                if pestaña in ['proyectos', 'tasks', 'maestro']:
                    st.session_state.hubo_error_conexion = True
                return pd.DataFrame(columns=columnas)
            for col in columnas:
                if col not in df.columns: 
                    if col in ['Archivado', 'Check']: df[col] = False
                    elif col == 'Division': df[col] = "General"
                    elif col in ['Meta', 'Tolerancia', 'Valor']: df[col] = 0.0
                    else: df[col] = ""
            return df
        except Exception as e:
            # Solo bloqueamos la conexión si falla una tabla crítica (evita bloquear por hojas secundarias faltantes)
            if pestaña in ['proyectos', 'tasks', 'maestro']:
                st.session_state.hubo_error_conexion = True
            return pd.DataFrame(columns=columnas)
    return pd.DataFrame(columns=columnas)

def guardar_tabla(df, pestaña):
    # 1. Si hubo error de conexión al cargar, bloqueamos cualquier escritura para proteger los datos en la nube
    if st.session_state.get('hubo_error_conexion', False):
        st.error(f"⚠️ Guardado bloqueado para '{pestaña}': Se detectó un fallo de conexión al iniciar la aplicación. Por favor, reintenta la conexión.")
        return False
        
    # 2. Si es una tabla crítica y viene vacía (0 filas), bloqueamos la escritura para evitar pérdidas accidentales
    if pestaña in ['proyectos', 'tasks', 'maestro'] and (df is None or len(df) == 0):
        st.error(f"⚠️ Guardado cancelado para '{pestaña}': Intento de guardar una tabla vacía. Esto previno la pérdida de tus datos.")
        return False
        
    if nube_ok and sheet_url:
        try:
            # Auto-sanación: si la pestaña no existe, la creamos usando gspread
            try:
                import gspread
                client = conn.client._client
                spreadsheet = client.open_by_url(sheet_url)
                try:
                    spreadsheet.worksheet(pestaña)
                except gspread.exceptions.WorksheetNotFound:
                    # Crear hoja de cálculo vacía
                    spreadsheet.add_worksheet(title=pestaña, rows="100", cols="20")
            except Exception as e_heal:
                pass

            conn.update(spreadsheet=sheet_url, worksheet=pestaña, data=df)
            return True
        except Exception as e:
            st.error(f"❌ Error al guardar '{pestaña}': {str(e)}")
            return False
    return False

def forzar_importacion():
    st.session_state.hubo_error_conexion = False  # Reseteamos la bandera al reintentar la conexión
    st.session_state.proyectos = cargar_tabla('proyectos', cols_proy)
    if 'Archivado' in st.session_state.proyectos.columns:
        st.session_state.proyectos['Archivado'] = st.session_state.proyectos['Archivado'].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)
    st.session_state.tasks = cargar_tabla('tasks', cols_tasks)
    st.session_state.maestro = cargar_tabla('maestro', cols_maestro)
    st.session_state.df_historial = cargar_tabla('historial', cols_hist)
    st.session_state.gg_log = cargar_tabla('gg_log', cols_gg)
    df_todo = cargar_tabla('logistica', cols_todo)
    if 'Check' in df_todo.columns:
        df_todo['Check'] = df_todo['Check'].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)
    st.session_state.todo_list = df_todo
    st.session_state.pagos = cargar_tabla('pagos_maestros', cols_pagos)
    st.session_state.p_info = cargar_tabla('partidas_info', cols_p_info)
    st.session_state.ingresos_socios = cargar_tabla('ingresos_socios', cols_ingresos)
    st.session_state.materiales = cargar_tabla('materiales', cols_mat)
    st.session_state.pop_matrix = cargar_tabla('pop_matrix', cols_pop)
    st.session_state.metricas_cfg = cargar_tabla('metricas_cfg', cols_met_cfg)
    st.session_state.metricas_log = cargar_tabla('metricas_log', cols_met_log)
    if not st.session_state.tasks.empty and 'Partida' in st.session_state.tasks.columns:
        st.session_state.partidas = st.session_state.tasks[['Proyecto', 'Partida']].drop_duplicates().rename(columns={'Partida': 'Nombre_Partida'})
    else:
        st.session_state.partidas = pd.DataFrame(columns=['Proyecto', 'Nombre_Partida'])



# CARGA INDIVIDUAL ESTRICTA
if 'hubo_error_conexion' not in st.session_state:
    st.session_state.hubo_error_conexion = False

if 'proyectos' not in st.session_state: 
    df_p = cargar_tabla('proyectos', cols_proy)
    if 'Archivado' in df_p.columns:
        df_p['Archivado'] = df_p['Archivado'].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)
    st.session_state.proyectos = df_p

if 'tasks' not in st.session_state: st.session_state.tasks = cargar_tabla('tasks', cols_tasks)
if 'maestro' not in st.session_state: st.session_state.maestro = cargar_tabla('maestro', cols_maestro)
if 'df_historial' not in st.session_state: st.session_state.df_historial = cargar_tabla('historial', cols_hist)
if 'gg_log' not in st.session_state: st.session_state.gg_log = cargar_tabla('gg_log', cols_gg)
if 'todo_list' not in st.session_state:
    df_todo = cargar_tabla('logistica', cols_todo)
    if 'Check' in df_todo.columns:
        df_todo['Check'] = df_todo['Check'].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)
    st.session_state.todo_list = df_todo
if 'pagos' not in st.session_state: st.session_state.pagos = cargar_tabla('pagos_maestros', cols_pagos)
if 'p_info' not in st.session_state: st.session_state.p_info = cargar_tabla('partidas_info', cols_p_info)
if 'ingresos_socios' not in st.session_state: st.session_state.ingresos_socios = cargar_tabla('ingresos_socios', cols_ingresos)
if 'materiales' not in st.session_state: st.session_state.materiales = cargar_tabla('materiales', cols_mat)
if 'pop_matrix' not in st.session_state: st.session_state.pop_matrix = cargar_tabla('pop_matrix', cols_pop)
if 'metricas_cfg' not in st.session_state: st.session_state.metricas_cfg = cargar_tabla('metricas_cfg', cols_met_cfg)
if 'metricas_log' not in st.session_state: st.session_state.metricas_log = cargar_tabla('metricas_log', cols_met_log)

# Formateadores incondicionales de Caché
if 'Archivado' in st.session_state.proyectos.columns:
    st.session_state.proyectos['Archivado'] = st.session_state.proyectos['Archivado'].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)
if 'Check' in st.session_state.todo_list.columns:
    st.session_state.todo_list['Check'] = st.session_state.todo_list['Check'].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)

if 'partidas' not in st.session_state:
    if not st.session_state.tasks.empty and 'Partida' in st.session_state.tasks.columns:
        st.session_state.partidas = st.session_state.tasks[['Proyecto', 'Partida']].drop_duplicates().rename(columns={'Partida': 'Nombre_Partida'})
    else: st.session_state.partidas = pd.DataFrame(columns=['Proyecto', 'Nombre_Partida'])

if 'vista_actual' not in st.session_state: st.session_state.vista_actual = 'main'
if 'proy_activo' not in st.session_state: st.session_state.proy_activo = None
if 'vdc_proy_activo' not in st.session_state: st.session_state.vdc_proy_activo = None
if 'cal_month_offset' not in st.session_state: st.session_state.cal_month_offset = 0

hora_peru = datetime.utcnow() - timedelta(hours=5)
fecha_hoy = pd.to_datetime(hora_peru.date())
df_hoy = pd.DataFrame({'Hoy': [fecha_hoy], 'Etiqueta': ['DIA ACTUAL']})

# ==========================================
# 3. LÓGICAS AI Y CÁLCULOS TÉCNICOS
# ==========================================
try:
    client_ia = genai.Client(api_key=st.secrets.get("GEMINI_API_KEY", ""))
    ai_conectada = True
except Exception as e:
    ai_conectada = False

def calcular_rating(nombre):
    base = 5
    penal_hist = len(st.session_state.df_historial[(st.session_state.df_historial['ID_Contratista'] == nombre) & (st.session_state.df_historial['Estado'].astype(str).str.contains('retraso', case=False, na=False))])
    penal_app = len(st.session_state.tasks[(st.session_state.tasks['Contratista'] == nombre) & (st.session_state.tasks['Estado'].astype(str).str.contains('retraso', case=False, na=False)) & (st.session_state.tasks['Culpa_Contratista'] == True)])
    notas = st.session_state.maestro.loc[st.session_state.maestro['ID_Contratista'] == nombre, 'Notas'].values
    notas_str = notas[0] if len(notas) > 0 and pd.notna(notas[0]) else ""
    rating_final = base - (penal_hist + penal_app) + (notas_str.count("[+]") * 0.5) - (notas_str.count("[-]") * 1.0)
    return max(1, min(5, int(rating_final)))

def extraer_esp():
    raw = st.session_state.maestro['Especialidad'].dropna().astype(str).tolist()
    todas = set([limpiar_especialidad(sub) for e in raw for sub in e.split(',') if limpiar_especialidad(sub)])
    return ["Ninguna"] + [e.replace("Albanileria", "Albañilería") for e in sorted(list(todas))]

def sugerir_contratista(esp_req, ubi_proy, req_i, req_f):
    if not esp_req or esp_req == "Ninguna": return None
    maestro = st.session_state.maestro.copy()
    candidatos = maestro[maestro['Especialidad'].apply(lambda x: limpiar_especialidad(x)).str.contains(limpiar_especialidad(esp_req), case=False, na=False)].copy()
    if candidatos.empty: return f"Alerta: Sin especialistas en '{esp_req}'."
    
    candidatos['Puntaje'] = 0
    if pd.notna(req_i) and pd.notna(req_f):
        for idx, r in candidatos.iterrows():
            c_n = r['ID_Contratista']
            t_c = st.session_state.tasks[(st.session_state.tasks['Contratista'] == c_n) & (st.session_state.tasks['Permitir_Cruce'] == False)]
            for _, t in t_c.iterrows():
                try:
                    t_i = pd.to_datetime(t['Inicio']).date() if pd.notna(t['Inicio']) else None
                    t_f = pd.to_datetime(t['Fin']).date() if pd.notna(t['Fin']) else None
                    if t_i and t_f and req_i <= t_f and t_i <= req_f:
                        candidatos.at[idx, 'Puntaje'] -= 1000 
                        break
                except: pass
                    
    candidatos = candidatos[candidatos['Puntaje'] >= 0]
    if candidatos.empty: return f"Alerta: Especialistas saturados en fecha seleccionada."
    
    candidatos.loc[candidatos['Ubicación_Base'] == ubi_proy, 'Puntaje'] += 2
    candidatos['Estrellas'] = [calcular_rating(n) for n in candidatos['ID_Contratista']]
    candidatos['Puntaje'] += candidatos['Estrellas']
    
    mejor = candidatos.sort_values(by='Puntaje', ascending=False).iloc[0]
    return f"Sugerencia {st.secrets.get('APP_TITLE', 'Found Operating Systems')}: {mejor['ID_Contratista']} (Rating: {mejor['Estrellas']}/5)."

def generar_tabla_cife(df):
    if df.empty:
        return ""
    
    html = """
    <div style="overflow-x: auto; margin: 15px 0 25px 0;">
        <table style="width: 100%; border-collapse: collapse; text-align: left; font-family: 'Outfit', 'Inter', sans-serif; font-size: 13px; color: #cbd5e1; background-color: #070B14; box-shadow: 0 4px 15px rgba(0,0,0,0.4); border-radius: 4px; overflow: hidden;">
            <thead>
                <tr style="border-top: 3px solid #FFB300; border-bottom: 2px solid #1e293b; background-color: #0d1424;">
                    <th style="padding: 14px 12px; color: #FFB300; font-weight: 800; text-transform: uppercase; width: 10%; text-align: center;">Pilar</th>
                    <th style="padding: 14px 12px; color: #FFB300; font-weight: 800; text-transform: uppercase; width: 8%; text-align: center;">Clasif.</th>
                    <th style="padding: 14px 12px; color: #FFB300; font-weight: 800; text-transform: uppercase; width: 34%;">Description</th>
                    <th style="padding: 14px 12px; color: #FFB300; font-weight: 800; text-transform: uppercase; width: 24%;">Metric</th>
                    <th style="padding: 14px 12px; color: #FFB300; font-weight: 800; text-transform: uppercase; width: 12%;">Target Value</th>
                    <th style="padding: 14px 12px; color: #FFB300; font-weight: 800; text-transform: uppercase; width: 12%;">Source</th>
                </tr>
            </thead>
            <tbody>
    """
    
    pilares_order = ["PPM", "ICE", "BIM"]
    rows_added = 0
    
    for pilar in pilares_order:
        df_p = df[df['Pilar'] == pilar]
        if df_p.empty:
            continue
            
        pilar_rowspan = len(df_p)
        first_row = True
        
        # Sort so PO is first, then CF
        df_p = df_p.copy()
        df_p['sort_idx'] = df_p['Clasificacion'].apply(lambda x: 0 if 'PO' in str(x) else 1)
        df_p = df_p.sort_values('sort_idx')
        
        for idx, row in df_p.iterrows():
            lbl_c = str(row['Clasificacion'])[:2]
            
            # Format target value beautifully
            cond = row['Condicion']
            
            try:
                meta = float(row['Meta']) if pd.notna(row['Meta']) and row['Meta'] is not None else 0.0
            except:
                meta = 0.0
                
            try:
                tol = float(row.get('Tolerancia', 0.0)) if pd.notna(row.get('Tolerancia', 0.0)) and row.get('Tolerancia', 0.0) is not None else 0.0
            except:
                tol = 0.0
                
            unidad = row.get('Unidad', '')
            
            # Formatting meta and tol values nicely (remove trailing .0 if integer-like)
            meta_str = f"{int(meta)}" if isinstance(meta, (int, float)) and hasattr(meta, 'is_integer') and meta.is_integer() else f"{meta:.2f}"
            tol_str = f"{int(tol)}" if isinstance(tol, (int, float)) and hasattr(tol, 'is_integer') and tol.is_integer() else f"{tol:.2f}"
            
            if cond == '±':
                target_str = f"{meta_str} {unidad} ± {tol_str}"
            else:
                target_str = f"{cond}{meta_str} {unidad}"
                
            # Row style
            row_border = "border-bottom: 1px solid #1e293b;"
            bg_color = "#070B14" if rows_added % 2 == 0 else "#0d1424"
            
            html += f'<tr style="background-color: {bg_color}; {row_border}">'
            
            if first_row:
                html += f'''
                    <td rowspan="{pilar_rowspan}" style="padding: 14px 12px; font-weight: 800; color: #ffffff; text-align: center; vertical-align: middle; border-right: 1px solid #1e293b; background-color: #0d1424; font-family: 'Outfit', sans-serif; font-size: 16px; letter-spacing: 1px; border-bottom: 1px solid #1e293b;">
                        {pilar}
                    </td>
                '''
                first_row = False
                
            html += f'''
                <td style="padding: 14px 12px; font-weight: bold; color: #FFB300; font-family: monospace; font-size: 13px; text-align: center; vertical-align: middle;">{lbl_c}</td>
                <td style="padding: 14px 12px; color: #cbd5e1; vertical-align: middle; line-height: 1.4; font-weight: 400;">{row['Descripcion']}</td>
                <td style="padding: 14px 12px; color: #94a3b8; vertical-align: middle; line-height: 1.4; font-weight: 400;">{row['Nombre']}</td>
                <td style="padding: 14px 12px; color: #FFB300; font-weight: 700; font-family: 'Outfit', sans-serif; vertical-align: middle;">{target_str}</td>
                <td style="padding: 14px 12px; color: #cbd5e1; font-family: monospace; vertical-align: middle;">{row['Fuente']}</td>
            </tr>
            '''
            rows_added += 1
            
    html += """
            </tbody>
        </table>
    </div>
    <style>
    /* Styling to match CIFE academic style but in dark theme */
    table tbody tr:last-child {
        border-bottom: 3px solid #FFB300 !important;
    }
    </style>
    """
    cleaned_html = "\n".join([line.strip() for line in html.split("\n")])
    return cleaned_html

df_tareas_activas = st.session_state.tasks.copy().dropna(subset=['Inicio', 'Fin'])
estado_dinamico = {}
carga_dinamica = {}

if not df_tareas_activas.empty:
    df_tareas_activas['Inicio_DT'] = pd.to_datetime(df_tareas_activas['Inicio'])
    df_tareas_activas['Fin_DT'] = pd.to_datetime(df_tareas_activas['Fin'])
    for _, m_row in st.session_state.maestro.iterrows():
        nombre_m = m_row['ID_Contratista']
        t_m = df_tareas_activas[df_tareas_activas['Contratista'] == nombre_m]
        en_obra_hoy = t_m[(t_m['Inicio_DT'] <= fecha_hoy) & (t_m['Fin_DT'] >= fecha_hoy)]
        estado_dinamico[nombre_m] = "En Ejecución" if not en_obra_hoy.empty else "Disponible"
        
        t_7d = t_m[(t_m['Inicio_DT'] <= fecha_hoy + timedelta(days=7)) & (t_m['Fin_DT'] >= fecha_hoy)]
        n_frentes = t_7d['Proyecto'].nunique()
        if n_frentes == 0: carga = "Libre"
        elif n_frentes == 1: carga = "Carga Óptima"
        else: carga = f"Saturado ({n_frentes} Frentes)"
        carga_dinamica[nombre_m] = carga
else:
    for _, m_row in st.session_state.maestro.iterrows():
        estado_dinamico[m_row['ID_Contratista']] = "Disponible"
        carga_dinamica[m_row['ID_Contratista']] = "Libre"

# ==========================================
# 4. SIDEBAR & HEADER
# ==========================================
with st.sidebar:
    st.markdown(f"<h2 style='color:#FFB300; font-family:monospace; text-align:center;'>{st.secrets.get('APP_TITLE', 'Found Operating Systems')}</h2>", unsafe_allow_html=True)
    if st.session_state.get('hubo_error_conexion', False):
        st.warning("⚠️ **Conexión Bloqueada**")
        st.info("Se detectaron datos vacíos o un fallo de conexión. Para evitar la pérdida de información en Google Sheets, la sincronización está deshabilitada temporalmente.")
        if st.button("🔄 REINTENTAR CONEXIÓN", type="primary", use_container_width=True):
            with st.spinner("Reintentando conexión..."):
                forzar_importacion()
                st.rerun()
    else:
        if st.button("SINCRONIZAR DATOS", type="primary", use_container_width=True):
            with st.spinner("Actualizando servidores..."):
                g1 = guardar_tabla(st.session_state.proyectos, 'proyectos')
                g2 = guardar_tabla(st.session_state.tasks, 'tasks')
                g3 = guardar_tabla(st.session_state.maestro, 'maestro')
                g_hist = guardar_tabla(st.session_state.df_historial, 'historial')
                g4 = guardar_tabla(st.session_state.gg_log, 'gg_log')
                g5 = guardar_tabla(st.session_state.todo_list, 'logistica')
                g6 = guardar_tabla(st.session_state.pagos, 'pagos_maestros')
                g7 = guardar_tabla(st.session_state.p_info, 'partidas_info')
                g8 = guardar_tabla(st.session_state.ingresos_socios, 'ingresos_socios')
                g9 = guardar_tabla(st.session_state.materiales, 'materiales')
                g10 = guardar_tabla(st.session_state.pop_matrix, 'pop_matrix')
                g11 = guardar_tabla(st.session_state.metricas_cfg, 'metricas_cfg')
                g12 = guardar_tabla(st.session_state.metricas_log, 'metricas_log')
                
                # Robust status validation: Critical vs. Secondary
                critical_ok = all([g1, g2, g3])
                secondary_failed = []
                for name, status in [('historial', g_hist), ('gg_log', g4), ('logistica', g5), ('pagos_maestros', g6), 
                                     ('partidas_info', g7), ('ingresos_socios', g8), ('materiales', g9), 
                                     ('pop_matrix', g10), ('metricas_cfg', g11), ('metricas_log', g12)]:
                    if not status:
                        secondary_failed.append(name)
                
                if critical_ok:
                    if secondary_failed:
                        st.warning(f"⚠️ Datos principales sincronizados. Falló guardado secundario en: {', '.join(secondary_failed)}")
                    else:
                        st.success("Sincronización exitosa.")
                else:
                    st.error("❌ Fallo en sincronización de datos críticos (proyectos, tareas o contratistas).")
    st.divider()
    
    st.markdown("#### 🤖 SOBRI - ASISTENTE VDC")
    if "messages" not in st.session_state: st.session_state.messages = [{"role": "assistant", "content": "Hola, soy Sobri. ¿En qué te puedo ayudar hoy?"}]
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]): st.write(msg["content"])
    if prompt := st.chat_input("Comandos o consultas..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.write(prompt)
        if ai_conectada:
            with st.spinner("Sobri está analizando..."):
                try:
                    ctx = f"PROYECTOS:\n{st.session_state.proyectos.to_csv()}\nTAREAS:\n{st.session_state.tasks.to_csv()}\nMAESTROS:\n{st.session_state.maestro.to_csv()}\nPAGOS:\n{st.session_state.pagos.to_csv()}\nPregunta: {prompt}"
                    response = client_ia.models.generate_content(
                        model='gemini-flash-latest',
                        contents=ctx,
                    )
                    respuesta = response.text
                except Exception as e: respuesta = f"⚠️ **Sobri AI no disponible temporalmente**\n\nEl servidor de inteligencia artificial está experimentando una alta demanda en este momento. Por favor, reintenta tu consulta en unos instantes.\n\n*Detalle técnico:* `{str(e)}`"
        else: respuesta = "Motor de Inteligencia Artificial (Sobri) desconectado."
        st.session_state.messages.append({"role": "assistant", "content": respuesta})
        with st.chat_message("assistant"): st.write(respuesta)
        st.rerun()

app_title = st.secrets.get("APP_TITLE", "Found Operating Systems")
logo_src = get_image_base64(st.secrets.get("LOGO_IMAGE", "Logo2.png"))
logo_html = f'<img src="{logo_src}" class="header-logo">' if logo_src else ""
st.markdown(f'''
    <div class="header-container">
        {logo_html}
        <div class="header-divider"></div>
        <div class="header-title-box">
            <h1 class="header-title">{app_title}</h1>
            <div class="header-subtitle">THE VDC SOFTWARE</div>
        </div>
    </div>''', unsafe_allow_html=True)

# ==========================================
# 5. VISTA DE CONTROL FINANCIERO FULLSCREEN
# ==========================================
if st.session_state.vista_actual == 'dashboard' and st.session_state.proy_activo:
    proy_name = st.session_state.proy_activo
    proy_data = st.session_state.proyectos[st.session_state.proyectos['Nombre'] == proy_name].iloc[0]
    
    if st.button("VOLVER A MATRIZ PRINCIPAL"): st.session_state.vista_actual = 'main'; st.rerun()

    st.markdown(f"<h3 style='color: {proy_data.get('Color', '#FFB300')}; margin-top: 15px; font-family: monospace;'>CONTROL FINANCIERO: {str(proy_name).upper()}</h3>", unsafe_allow_html=True)
    st.divider()
    
    df_gg_proy = st.session_state.gg_log[st.session_state.gg_log['Proyecto'] == proy_name].copy()
    gg_gastado_total = pd.to_numeric(df_gg_proy['Monto'], errors='coerce').sum() if not df_gg_proy.empty else 0.0
    gg_restante = float(proy_data.get('GG_Presupuesto', 0)) - gg_gastado_total
    
    df_pagos_proy = st.session_state.pagos[st.session_state.pagos['Proyecto'] == proy_name].copy()
    total_pagado_maestros = pd.to_numeric(df_pagos_proy['Monto'], errors='coerce').sum() if not df_pagos_proy.empty else 0.0
    presupuesto_restante = float(proy_data.get('Presupuesto', 0)) - total_pagado_maestros

    util_meta = float(proy_data.get('Utilidades', 0))
    df_ing_proy = st.session_state.ingresos_socios[(st.session_state.ingresos_socios['Proyecto'] == proy_name) & (st.session_state.ingresos_socios['Categoria'] == 'Utilidades')]
    utilidad_real = pd.to_numeric(df_ing_proy['Monto'], errors='coerce').sum() if not df_ing_proy.empty else 0.0

    tareas_proy = st.session_state.tasks[st.session_state.tasks['Proyecto'] == proy_name]
    t_totales = len(tareas_proy)
    t_a_tiempo = len(tareas_proy[tareas_proy['Estado'].astype(str).str.contains('Completado', case=False, na=False)])
    ppc = (t_a_tiempo / t_totales * 100) if t_totales > 0 else 0.0
    
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.markdown(f"<div class='metric-card'><h4>Presupuesto Total</h4><h2>S/ {float(proy_data.get('Presupuesto', 0)):,.2f}</h2><small style='color:#3b82f6;'>Pagado: S/ {total_pagado_maestros:,.2f}</small></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='metric-card'><h4>Ppto. Restante</h4><h2 style='color:#FFB300;'>S/ {presupuesto_restante:,.2f}</h2><small>Saldo a favor</small></div>", unsafe_allow_html=True)
    
    col_ut = "#10b981" if utilidad_real >= util_meta else "#FFB300" 
    c3.markdown(f"<div class='metric-card'><h4>Utilidades</h4><h2 style='color: {col_ut};'>S/ {utilidad_real:,.2f}</h2><small style='color:#94a3b8;'>Meta: S/{util_meta:,.2f}</small></div>", unsafe_allow_html=True)
    
    c4.markdown(f"<div class='metric-card'><h4>Presupuesto GG</h4><h2>S/ {float(proy_data.get('GG_Presupuesto', 0)):,.2f}</h2></div>", unsafe_allow_html=True)
    c5.markdown(f"<div class='metric-card'><h4>Caja GG Restante</h4><h2 style='color: {'#ef4444' if gg_restante < 0 else '#10b981'};'>S/ {gg_restante:,.2f}</h2><small>Gastado: S/ {gg_gastado_total:,.2f}</small></div>", unsafe_allow_html=True)
    c6.markdown(f"<div class='metric-card'><h4>PPC (Plan Cumplido)</h4><h2 style='color: #FFB300;'>{ppc:.1f}%</h2><small>Tareas completadas</small></div>", unsafe_allow_html=True)
    
    st.divider()
    st.markdown("#### REGISTRO DE GASTOS GENERALES (SALIDAS)")
    with st.form("form_nuevo_gg", clear_on_submit=True):
        col_g1, col_g2, col_g3 = st.columns([2, 4, 2])
        n_resp = col_g1.selectbox("Responsable (Pagó)", SOCIOS)
        n_conc = col_g2.text_input("Concepto de Gasto")
        n_monto = col_g3.number_input("Monto (S/)", min_value=0.0, format="%.2f")
        if st.form_submit_button("REGISTRAR SALIDA GG") and n_conc and n_monto > 0:
            nueva_fila = pd.DataFrame([{'Proyecto': proy_name, 'Fecha': fecha_hoy.strftime("%d/%m/%Y"), 'Responsable': n_resp, 'Concepto': n_conc, 'Monto': n_monto}])
            st.session_state.gg_log = pd.concat([st.session_state.gg_log, nueva_fila], ignore_index=True); st.rerun()
            
    if not df_gg_proy.empty:
        updated_gg = st.data_editor(df_gg_proy.drop(columns=['Proyecto']), use_container_width=True, hide_index=True, num_rows="dynamic", key="ed_gg")
        if df_gg_proy.drop(columns=['Proyecto']).astype(str).to_dict() != updated_gg.astype(str).to_dict():
            st.session_state.gg_log = st.session_state.gg_log[st.session_state.gg_log['Proyecto'] != proy_name]
            updated_gg['Proyecto'] = proy_name
            st.session_state.gg_log = pd.concat([st.session_state.gg_log, updated_gg], ignore_index=True); st.rerun()

    st.divider()
    st.markdown("#### HISTORIAL DE PAGOS A CONTRATISTAS (POR PARTIDA)")
    if not df_pagos_proy.empty:
        cambios_pagos = False
        lista_nuevos_pagos = []
        for p_nom in df_pagos_proy['Partida'].unique():
            df_pact_dash = st.session_state.p_info[(st.session_state.p_info['Proyecto'] == proy_name) & (st.session_state.p_info['Nombre_Partida'] == p_nom)]
            monto_pactado_dash = float(df_pact_dash['Monto_Pactado'].iloc[0]) if not df_pact_dash.empty else 0.0
            df_p = df_pagos_proy[df_pagos_proy['Partida'] == p_nom]
            monto_pagado_dash = pd.to_numeric(df_p['Monto'], errors='coerce').sum()
            saldo_dash = monto_pactado_dash - monto_pagado_dash
            color_saldo_dash = "#10b981" if saldo_dash >= 0 else "#ef4444"
            
            st.markdown(f"<div style='font-family:monospace; font-size:13px; margin-top:15px; margin-bottom:5px; padding-bottom:5px; border-bottom:1px solid #1e293b;'><span style='color:#FFB300; font-weight:bold;'>PARTIDA: {p_nom.upper()}</span> &nbsp;|&nbsp; <span style='color:#cbd5e1;'>Pactado: S/{monto_pactado_dash:,.2f}</span> &nbsp;|&nbsp; <span style='color:#3b82f6;'>Pagado: S/{monto_pagado_dash:,.2f}</span> &nbsp;|&nbsp; <span style='color:{color_saldo_dash};'>Saldo: S/{saldo_dash:,.2f}</span></div>", unsafe_allow_html=True)
            
            df_p_edit = df_p.drop(columns=['Proyecto', 'ID', 'Partida'])
            cols_order = ['Fecha', 'Contratista', 'Monto', 'Tipo', 'Notas']
            df_p_edit = df_p_edit[[c for c in cols_order if c in df_p_edit.columns] + [c for c in df_p_edit.columns if c not in cols_order]]
            df_p_edit['Notas'] = df_p_edit['Notas'].fillna("").astype(str).replace('nan', '').replace('None', '')
            
            upd_p = st.data_editor(df_p_edit, use_container_width=True, hide_index=True, num_rows="dynamic", key=f"ed_pagos_dash_{proy_name}_{p_nom}", column_config={"Notas": st.column_config.TextColumn("Notas")})
            
            if df_p_edit.astype(str).to_dict() != upd_p.astype(str).to_dict(): cambios_pagos = True
            upd_p['Partida'] = p_nom
            lista_nuevos_pagos.append(upd_p)
            
        if cambios_pagos:
            st.session_state.pagos = st.session_state.pagos[st.session_state.pagos['Proyecto'] != proy_name]
            if lista_nuevos_pagos:
                df_concat = pd.concat(lista_nuevos_pagos, ignore_index=True)
                df_concat['Proyecto'] = proy_name
                df_concat['ID'] = [datetime.now().timestamp() + i for i in range(len(df_concat))]
                for c in cols_pagos:
                    if c not in df_concat.columns: df_concat[c] = ""
                st.session_state.pagos = pd.concat([st.session_state.pagos, df_concat[cols_pagos]], ignore_index=True)
            st.rerun()
    else: st.info("Sin registros de pagos. Regístralos en la Matriz de Operaciones.")

    st.divider()
    st.markdown("#### DIAGRAMA DE SECUENCIA (GANTT)")
    df_gantt_p = st.session_state.tasks[st.session_state.tasks['Proyecto'] == proy_name].copy().dropna(subset=['Inicio', 'Fin'])
    if not df_gantt_p.empty:
        df_gantt_p['Inicio'] = pd.to_datetime(df_gantt_p['Inicio'])
        df_gantt_p['Fin_Visual'] = pd.to_datetime(df_gantt_p['Fin'])
        mask_1day = df_gantt_p['Inicio'].dt.date == df_gantt_p['Fin_Visual'].dt.date
        df_gantt_p.loc[mask_1day, 'Fin_Visual'] = df_gantt_p['Fin_Visual'] + timedelta(days=1)
        
        chart_p = alt.Chart(df_gantt_p).mark_bar(cornerRadius=2).encode(
            x=alt.X('Inicio:T', title='Timeline', axis=alt.Axis(gridColor='#1e293b', domainColor='#1e293b', format='%d %b')), 
            x2='Fin_Visual:T', 
            y=alt.Y('Tarea:N', sort='x', title='', axis=alt.Axis(labelColor='#cbd5e1')),
            color=alt.Color('Partida:N', scale=alt.Scale(scheme='dark2')), 
            tooltip=['Partida', 'Tarea', 'Contratista', 'Inicio', 'Fin']
        )
        linea_hoy = alt.Chart(df_hoy).mark_rule(color='#FFB300', strokeWidth=2).encode(x='Hoy:T')
        gantt_final = alt.layer(chart_p, linea_hoy).properties(height=350).configure_view(strokeOpacity=0).configure_axis(grid=True).interactive(bind_y=False)
        st.altair_chart(gantt_final, use_container_width=True)

# ==========================================
# 6. ENTORNO VDC HUB (AISLADO)
# ==========================================
elif st.session_state.vista_actual == 'vdc_hub' and st.session_state.vdc_proy_activo:
    v_proy = st.session_state.vdc_proy_activo
    if st.button("VOLVER A MATRIZ GENERAL"): st.session_state.vista_actual = 'main'; st.rerun()
    
    st.markdown(f"<h2 class='vdc-hub-title'>VDC PROJECT HUB: {v_proy.upper()}</h2>", unsafe_allow_html=True)
    st.divider()
    
    vh1, vh2 = st.tabs(["[ FRAMEWORK ]", "[ MÉTRICAS ]"])
    
    with vh1:
        st.markdown("### ALINEACIÓN ESTRATÉGICA (MATRIZ P.O.P)")
        df_pop = st.session_state.pop_matrix[st.session_state.pop_matrix['Proyecto'] == v_proy]
        if df_pop.empty: df_pop = pd.DataFrame([{'Proyecto': v_proy, 'Obj_Cliente': '', 'Obj_Proyecto': '', 'Prod_Fun': '', 'Prod_For': '', 'Prod_Beh': '', 'Org_Fun': '', 'Org_For': '', 'Org_Beh': '', 'Proc_Fun': '', 'Proc_For': '', 'Proc_Beh': ''}])
        r_pop = df_pop.iloc[0]
        
        with st.form("form_pop"):
            st.markdown("**OBJETIVOS GLOBALES**")
            c_oa, c_ob = st.columns(2)
            val_oc = c_oa.text_area("Objetivo del Cliente (Negocio)", value=r_pop['Obj_Cliente'])
            val_op = c_ob.text_area("Objetivo del Proyecto (Ingeniería)", value=r_pop['Obj_Proyecto'])
            
            st.markdown("**MATRIZ POP**")
            f1, f2, f3 = st.columns(3)
            f1.markdown("<div style='text-align:center; font-family:monospace; color:#94a3b8; border-bottom:1px solid #1e293b; padding-bottom:5px;'>FUNCIÓN</div>", unsafe_allow_html=True)
            f2.markdown("<div style='text-align:center; font-family:monospace; color:#94a3b8; border-bottom:1px solid #1e293b; padding-bottom:5px;'>FORMA</div>", unsafe_allow_html=True)
            f3.markdown("<div style='text-align:center; font-family:monospace; color:#94a3b8; border-bottom:1px solid #1e293b; padding-bottom:5px;'>COMPORTAMIENTO</div>", unsafe_allow_html=True)
            
            st.markdown("<span style='color:#FFB300; font-family:monospace;'>PRODUCTO (BIM)</span>", unsafe_allow_html=True)
            p1, p2, p3 = st.columns(3)
            pf = p1.text_area("PF", value=r_pop['Prod_Fun'], label_visibility="collapsed")
            po = p2.text_area("PO", value=r_pop['Prod_For'], label_visibility="collapsed")
            pb = p3.text_area("PB", value=r_pop['Prod_Beh'], label_visibility="collapsed")
            
            st.markdown("<span style='color:#FFB300; font-family:monospace;'>ORGANIZACIÓN (ICE)</span>", unsafe_allow_html=True)
            o1, o2, o3 = st.columns(3)
            of = o1.text_area("OF", value=r_pop['Org_Fun'], label_visibility="collapsed")
            oo = o2.text_area("OO", value=r_pop['Org_For'], label_visibility="collapsed")
            ob = o3.text_area("OB", value=r_pop['Org_Beh'], label_visibility="collapsed")
            
            st.markdown("<span style='color:#FFB300; font-family:monospace;'>PROCESO (PPM)</span>", unsafe_allow_html=True)
            pr1, pr2, pr3 = st.columns(3)
            prf = pr1.text_area("PRF", value=r_pop['Proc_Fun'], label_visibility="collapsed")
            pro = pr2.text_area("PRO", value=r_pop['Proc_For'], label_visibility="collapsed")
            prb = pr3.text_area("PRB", value=r_pop['Proc_Beh'], label_visibility="collapsed")
            
            if st.form_submit_button("GUARDAR MATRIZ POP"):
                st.session_state.pop_matrix = st.session_state.pop_matrix[st.session_state.pop_matrix['Proyecto'] != v_proy]
                n_p = pd.DataFrame([{'Proyecto': v_proy, 'Obj_Cliente': val_oc, 'Obj_Proyecto': val_op, 'Prod_Fun': pf, 'Prod_For': po, 'Prod_Beh': pb, 'Org_Fun': of, 'Org_For': oo, 'Org_Beh': ob, 'Proc_Fun': prf, 'Proc_For': pro, 'Proc_Beh': prb}])
                st.session_state.pop_matrix = pd.concat([st.session_state.pop_matrix, n_p], ignore_index=True); st.rerun()

        st.divider()
        # VDC FRAMEWORK PERSISTENTE
        if r_pop['Obj_Cliente'].strip() != "" or r_pop['Obj_Proyecto'].strip() != "":
            st.markdown("<h3 style='color:#cbd5e1; text-align:center;'>VDC FRAMEWORK</h3>", unsafe_allow_html=True)
            st.markdown(f"<div class='vdc-framework-box'><div class='vdc-framework-title' style='color:#FFB300;'>OBJETIVO DEL CLIENTE</div>{r_pop['Obj_Cliente']}</div>", unsafe_allow_html=True)
            st.markdown("<div class='vdc-arrow'>&#8593;</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='vdc-framework-box'><div class='vdc-framework-title' style='color:#FFB300;'>OBJETIVO DEL PROYECTO</div>{r_pop['Obj_Proyecto']}</div>", unsafe_allow_html=True)
            st.markdown("<div class='vdc-arrow'>&#8593;</div>", unsafe_allow_html=True)
            
            fw1, fw2, fw3 = st.columns(3)
            fw1.markdown(f"<div class='vdc-framework-box' style='height:100%;'><div class='vdc-framework-title' style='color:#FFB300;'>PPM</div>{r_pop['Proc_For']}</div>", unsafe_allow_html=True)
            fw2.markdown(f"<div class='vdc-framework-box' style='height:100%;'><div class='vdc-framework-title' style='color:#FFB300;'>ICE</div>{r_pop['Org_For']}</div>", unsafe_allow_html=True)
            fw3.markdown(f"<div class='vdc-framework-box' style='height:100%;'><div class='vdc-framework-title' style='color:#FFB300;'>BIM</div>{r_pop['Prod_For']}</div>", unsafe_allow_html=True)

    with vh2:
        st.markdown("### PANEL DE CONTROL DE PRODUCCIÓN")
        df_cfg = st.session_state.metricas_cfg[st.session_state.metricas_cfg['Proyecto'] == v_proy]
        
        if df_cfg.empty: st.info("No hay indicadores configurados para este frente.")
        else:
            st.markdown("#### 📊 MATRIZ RESUMEN DE MÉTRICAS (CIFE)")
            st.markdown(generar_tabla_cife(df_cfg), unsafe_allow_html=True)
            st.divider()
            
            for i, m in df_cfg.iterrows():
                logs = st.session_state.metricas_log[st.session_state.metricas_log['ID_Metrica'] == m['ID_Metrica']]
                
                with st.container(border=True):
                    lbl_c = str(m.get('Clasificacion', 'PO/CF'))[:2]
                    st.markdown(f"<h5 style='color:#FFB300; margin-bottom:0;'>[{m['Pilar']} | {lbl_c}] {m['Descripcion']}</h5>", unsafe_allow_html=True)
                    st.markdown(f"<small style='color:#94a3b8;'>Métrica: {m['Nombre']} | Target: {m['Condicion']} {m['Meta']} {m.get('Unidad', '')}</small>", unsafe_allow_html=True)
                    
                    # Popover to edit or delete metric
                    with st.popover("⚙️ CONFIGURAR MÉTRICA"):
                        with st.form(f"f_edit_met_{m['ID_Metrica']}"):
                            c1, c2, c3 = st.columns([1, 1, 2])
                            edit_pi = c1.selectbox("Pilar Metodológico", ["ICE", "BIM", "PPM"], index=["ICE", "BIM", "PPM"].index(m['Pilar']) if m['Pilar'] in ["ICE", "BIM", "PPM"] else 0)
                            clasif_opts = ["PO (Objetivo de Producción)", "CF (Factor Controlable)"]
                            m_cl = m.get('Clasificacion', "PO (Objetivo de Producción)")
                            c_idx = clasif_opts.index(m_cl) if m_cl in clasif_opts else 0
                            edit_clasif = c2.selectbox("Clasificación VDC", clasif_opts, index=c_idx)
                            edit_desc = c3.text_input("Descripción", value=m.get('Descripcion', ''))
                            
                            edit_no = st.text_input("Métrica (Frase del valor cuantitativo)", value=m.get('Nombre', ''))
                            
                            c4, c5, c6 = st.columns([1, 1, 1])
                            edit_cond = c4.selectbox("Condición", ["≥", "≤", "±"], index=["≥", "≤", "±"].index(m['Condicion']) if m['Condicion'] in ["≥", "≤", "±"] else 0)
                            try:
                                val_me = float(m['Meta']) if pd.notna(m['Meta']) and m['Meta'] is not None else 0.0
                            except:
                                val_me = 0.0
                            try:
                                val_tol = float(m.get('Tolerancia', 0.0)) if pd.notna(m.get('Tolerancia', 0.0)) and m.get('Tolerancia', 0.0) is not None else 0.0
                            except:
                                val_tol = 0.0
                            
                            edit_me = c5.number_input("Target Value", format="%.2f", value=val_me)
                            edit_tol = c6.number_input("Tolerancia (Si aplica ±)", value=val_tol, format="%.2f")
                            
                            c7, c8 = st.columns(2)
                            edit_und = c7.text_input("Unidad (días, %, semanas)", value=m.get('Unidad', ''))
                            edit_fuen = c8.text_input("Fuente de información", value=m.get('Fuente', ''))
                            
                            col_submit, col_delete = st.columns(2)
                            if col_submit.form_submit_button("ACTUALIZAR MÉTRICA"):
                                idx_m = st.session_state.metricas_cfg[st.session_state.metricas_cfg['ID_Metrica'] == m['ID_Metrica']].index[0]
                                st.session_state.metricas_cfg.at[idx_m, 'Pilar'] = edit_pi
                                st.session_state.metricas_cfg.at[idx_m, 'Clasificacion'] = edit_clasif
                                st.session_state.metricas_cfg.at[idx_m, 'Descripcion'] = edit_desc
                                st.session_state.metricas_cfg.at[idx_m, 'Nombre'] = edit_no
                                st.session_state.metricas_cfg.at[idx_m, 'Condicion'] = edit_cond
                                st.session_state.metricas_cfg.at[idx_m, 'Meta'] = edit_me
                                st.session_state.metricas_cfg.at[idx_m, 'Tolerancia'] = edit_tol
                                st.session_state.metricas_cfg.at[idx_m, 'Unidad'] = edit_und
                                st.session_state.metricas_cfg.at[idx_m, 'Fuente'] = edit_fuen
                                st.rerun()
                                
                            if col_delete.form_submit_button("🗑️ ELIMINAR MÉTRICA", type="primary"):
                                st.session_state.metricas_cfg = st.session_state.metricas_cfg[st.session_state.metricas_cfg['ID_Metrica'] != m['ID_Metrica']]
                                st.session_state.metricas_log = st.session_state.metricas_log[st.session_state.metricas_log['ID_Metrica'] != m['ID_Metrica']]
                                st.rerun()
                    
                    if not logs.empty:
                        # Sanitización a prueba de fallos para evitar TypeError si existen valores None, NaN o vacíos
                        val_raw = logs['Valor'].iloc[-1]
                        try:
                            val = float(val_raw) if pd.notna(val_raw) and val_raw is not None else 0.0
                        except:
                            val = 0.0
                            
                        try:
                            meta = float(m['Meta']) if pd.notna(m['Meta']) and m['Meta'] is not None else 0.0
                        except:
                            meta = 0.0
                            
                        try:
                            tol = float(m.get('Tolerancia', 0)) if pd.notna(m.get('Tolerancia', 0)) and m.get('Tolerancia', 0) is not None else 0.0
                        except:
                            tol = 0.0
                        
                        falla = False
                        if m['Condicion'] == "≥": falla = val < meta
                        elif m['Condicion'] == "≤": falla = val > meta
                        elif m['Condicion'] == "±": falla = abs(val - meta) > tol
                        
                        if falla:
                            st.markdown(f"<div style='background-color:#ef444422; border-left:3px solid #ef4444; padding:8px; margin-top:10px; font-size:12px;'><b style='color:#ef4444;'>ALERTA {m['Pilar']}:</b> Desviación en el Target Value.</div>", unsafe_allow_html=True)
                            if ai_conectada and st.button("Analizar Desviación con Sobri AI", key=f"ai_{m['ID_Metrica']}"):
                                with st.spinner("Sobri está analizando causas raíz..."):
                                    prompt_ai = f"Analiza esta desviación VDC y sugiere una acción correctiva breve: Pilar: {m['Pilar']}, Métrica: {m['Nombre']}, Meta: {m['Condicion']} {meta}, Último Valor: {val}. Proyecto POP: {r_pop.to_dict()}"
                                    try:
                                        response = client_ia.models.generate_content(
                                            model='gemini-flash-latest',
                                            contents=prompt_ai,
                                        )
                                        respuesta = response.text
                                        st.info(f"**Análisis de Sobri AI:** {respuesta}")
                                    except Exception as e_ai:
                                        st.error(f"⚠️ **Sobri AI no disponible temporalmente**\n\nEl servidor de inteligencia artificial está experimentando una alta demanda en este momento o hay un problema de disponibilidad. Por favor, reintenta tu análisis en unos instantes.\n\n*Detalle técnico:* `{str(e_ai)}`")
                        
                        chart = alt.Chart(logs).mark_line(point=True, color='#FFB300').encode(
                            x=alt.X('Instancia:N', title='Período', sort=None),
                            y=alt.Y('Valor:Q', title=f"Valor ({m.get('Unidad', '')})"),
                            tooltip=['Instancia', 'Valor', 'Fecha']
                        )
                        rule = alt.Chart(pd.DataFrame({'Meta': [meta]})).mark_rule(color='#ef4444', strokeDash=[4,4]).encode(y='Meta:Q')
                        st.altair_chart(chart + rule, use_container_width=True)
                    else:
                        st.info("Sin registros de data acumulativa.")
                    
                    # Editor de registros históricos inline (práctico y rápido)
                    st.markdown("<div style='font-family: monospace; font-size: 11px; color: #FFB300; margin-top: 15px; margin-bottom: 5px; font-weight: bold;'>✏️ EDICIÓN RÁPIDA DE REGISTROS HISTÓRICOS</div>", unsafe_allow_html=True)
                    
                    logs_df = st.session_state.metricas_log[st.session_state.metricas_log['ID_Metrica'] == m['ID_Metrica']].copy()
                    
                    # Sanitización de datos
                    logs_df['Valor'] = pd.to_numeric(logs_df['Valor'], errors='coerce').fillna(0.0)
                    logs_df['Fecha'] = logs_df['Fecha'].fillna("").astype(str)
                    logs_df['Instancia'] = logs_df['Instancia'].fillna("").astype(str)
                    logs_df['Notas'] = logs_df['Notas'].fillna("").astype(str).replace('nan', '').replace('None', '')
                    
                    cols_to_show = ['Fecha', 'Instancia', 'Valor', 'Notas']
                    df_to_edit = logs_df[cols_to_show].copy()
                    
                    updated_logs = st.data_editor(
                        df_to_edit,
                        use_container_width=True,
                        hide_index=True,
                        num_rows="dynamic",
                        key=f"ed_logs_{m['ID_Metrica']}",
                        column_config={
                            "Fecha": st.column_config.TextColumn("Fecha", help="Formato DD/MM (ej: 20/05)"),
                            "Instancia": st.column_config.TextColumn("Instancia (Período)", help="Ej: ICE 1, Semana 3"),
                            "Valor": st.column_config.NumberColumn("Valor Registrado", format="%.2f", help="Valor cuantitativo"),
                            "Notas": st.column_config.TextColumn("Notas", help="Notas adicionales"),
                        }
                    )
                    
                    if df_to_edit.astype(str).to_dict() != updated_logs.astype(str).to_dict():
                        # Limpiar logs previos para esta métrica
                        st.session_state.metricas_log = st.session_state.metricas_log[st.session_state.metricas_log['ID_Metrica'] != m['ID_Metrica']]
                        
                        if not updated_logs.empty:
                            updated_logs = updated_logs.reset_index(drop=True)
                            updated_logs['ID_Metrica'] = m['ID_Metrica']
                            
                            # Preservar o asignar nuevos IDs únicos
                            new_ids = []
                            for idx, row in updated_logs.iterrows():
                                if idx < len(logs_df):
                                    orig_id = logs_df.iloc[idx]['ID_Log']
                                    if pd.notna(orig_id) and str(orig_id).strip() != "":
                                        new_ids.append(orig_id)
                                        continue
                                new_ids.append(datetime.now().timestamp() + idx * 0.001)
                            
                            updated_logs['ID_Log'] = new_ids
                            # Rellenar fecha hoy por defecto si está vacía
                            # Sanitizar y forzar tipos de datos correctos para evitar None/NaN en las celdas
                            updated_logs['Valor'] = pd.to_numeric(updated_logs['Valor'], errors='coerce').fillna(0.0)
                            updated_logs['Fecha'] = updated_logs['Fecha'].fillna("").astype(str).apply(lambda x: fecha_hoy.strftime("%d/%m") if not str(x).strip() or str(x).lower() in ['nan', 'none'] else x)
                            updated_logs['Instancia'] = updated_logs['Instancia'].fillna("").astype(str)
                            updated_logs['Notas'] = updated_logs['Notas'].fillna("").astype(str).replace('nan', '').replace('None', '')
                            
                            # Asegurar columnas del esquema
                            for col in cols_met_log:
                                if col not in updated_logs.columns:
                                    updated_logs[col] = ""
                                    
                            # Reordenar y acoplar al estado global
                            st.session_state.metricas_log = pd.concat([st.session_state.metricas_log, updated_logs[cols_met_log]], ignore_index=True)
                        st.rerun()

            st.divider()
            st.markdown("#### INGRESO DE DATOS ACUMULATIVOS")
            
            # Garantizar la persistencia y limpieza de los inputs en el estado de la sesión
            if 'form_instancia' not in st.session_state:
                st.session_state.form_instancia = ""
            if 'form_valor' not in st.session_state:
                st.session_state.form_valor = 0.0

            with st.form("f_data_vdc", clear_on_submit=False):
                c_sel, c_ins, c_val = st.columns([4, 2, 2])
                list_metrics = df_cfg['Nombre'].tolist()
                default_idx = 0
                if 'last_sel_metric' in st.session_state and st.session_state.last_sel_metric in list_metrics:
                    default_idx = list_metrics.index(st.session_state.last_sel_metric)
                s_m = c_sel.selectbox("Seleccionar Métrica", list_metrics, index=default_idx)
                v_i = c_ins.text_input("Instancia (Ej: ICE 1, Semana 3)", value=st.session_state.form_instancia)
                v_n = c_val.number_input("Valor Registrado", format="%.2f", value=st.session_state.form_valor)
                if st.form_submit_button("PROCESAR REGISTRO"):
                    if not v_i.strip():
                        st.error("Por favor, ingrese una instancia válida (ej. ICE 1, Semana 3).")
                    else:
                        st.session_state.last_sel_metric = s_m
                        st.session_state.form_instancia = ""
                        st.session_state.form_valor = 0.0
                        id_m = df_cfg[df_cfg['Nombre'] == s_m]['ID_Metrica'].iloc[0]
                        n_l = pd.DataFrame([{'ID_Log': datetime.now().timestamp(), 'ID_Metrica': id_m, 'Fecha': fecha_hoy.strftime("%d/%m"), 'Instancia': v_i, 'Valor': v_n, 'Notas': ''}])
                        st.session_state.metricas_log = pd.concat([st.session_state.metricas_log, n_l], ignore_index=True)
                        st.rerun()

        with st.expander("CREAR MÉTRICA DE PRODUCCIÓN"):
            metricas_predefinidas = {
                "Personalizada (Crear desde cero)": {"Pilar": "ICE", "Clasificacion": "PO (Objetivo de Producción)", "Descripcion": "", "Nombre": "", "Condicion": "≥", "Meta": 0.0, "Tolerancia": 0.0, "Unidad": "", "Fuente": ""},
                "PPM: PPC": {"Pilar": "PPM", "Clasificacion": "PO (Objetivo de Producción)", "Descripcion": "Meeting the deadlines for deliverables", "Nombre": "Percentage of Plan Completed (PPC)", "Condicion": "≥", "Meta": 85.0, "Tolerancia": 0.0, "Unidad": "%", "Fuente": "Schedule"},
                "BIM: % Modelado": {"Pilar": "BIM", "Clasificacion": "CF (Factor Controlable)", "Descripcion": "Generate a 3D LOD 300 model", "Nombre": "Percentage of modeled information", "Condicion": "≥", "Meta": 100.0, "Tolerancia": 0.0, "Unidad": "%", "Fuente": "Revit Model"},
                "ICE: Interferencias Resueltas": {"Pilar": "ICE", "Clasificacion": "PO (Objetivo de Producción)", "Descripcion": "Having resolved the scheduled issues", "Nombre": "Percentage of issues resolved per session", "Condicion": "±", "Meta": 100.0, "Tolerancia": 10.0, "Unidad": "%", "Fuente": "Interference Log"},
                "ICE: Asistencia": {"Pilar": "ICE", "Clasificacion": "PO (Objetivo de Producción)", "Descripcion": "Decision makers attendance", "Nombre": "Percentage of guest attendance", "Condicion": "±", "Meta": 100.0, "Tolerancia": 10.0, "Unidad": "%", "Fuente": "Sessions Documentation"},
                "ICE: Anticipación de Info": {"Pilar": "ICE", "Clasificacion": "CF (Factor Controlable)", "Descripcion": "Working days in advance for delivery of info", "Nombre": "Days in advance for information delivery", "Condicion": "±", "Meta": 3.0, "Tolerancia": 1.0, "Unidad": "días", "Fuente": "Emails / CDE"}
            }
            
            plantilla_sel = st.selectbox("Plantillas VDC (CIFE)", list(metricas_predefinidas.keys()))
            p_data = metricas_predefinidas[plantilla_sel]
            
            with st.form("f_cfg_met"):
                c1, c2, c3 = st.columns([1, 1, 2])
                n_pi = c1.selectbox("Pilar Metodológico", ["ICE", "BIM", "PPM"], index=["ICE", "BIM", "PPM"].index(p_data["Pilar"]))
                n_clasif = c2.selectbox("Clasificación VDC", ["PO (Objetivo de Producción)", "CF (Factor Controlable)"], index=["PO (Objetivo de Producción)", "CF (Factor Controlable)"].index(p_data["Clasificacion"]))
                n_desc = c3.text_input("Descripción", value=p_data["Descripcion"])
                
                n_no = st.text_input("Métrica (Frase del valor cuantitativo)", value=p_data["Nombre"])
                
                c4, c5, c6 = st.columns([1, 1, 1])
                n_cond = c4.selectbox("Condición", ["≥", "≤", "±"], index=["≥", "≤", "±"].index(p_data["Condicion"]))
                n_me = c5.number_input("Target Value", format="%.2f", value=float(p_data["Meta"]))
                n_tol = c6.number_input("Tolerancia (Si aplica ±)", value=float(p_data["Tolerancia"]), format="%.2f")
                
                c7, c8 = st.columns(2)
                n_und = c7.text_input("Unidad (días, %, semanas)", value=p_data["Unidad"])
                n_fuen = c8.text_input("Fuente de información", value=p_data["Fuente"])

                if st.form_submit_button("AÑADIR MÉTRICA"):
                    n_id = f"MET_{datetime.now().timestamp()}"
                    n_df = pd.DataFrame([{'ID_Metrica': n_id, 'Proyecto': v_proy, 'Pilar': n_pi, 'Clasificacion': n_clasif, 'Descripcion': n_desc, 'Nombre': n_no, 'Condicion': n_cond, 'Meta': n_me, 'Tolerancia': n_tol, 'Unidad': n_und, 'Fuente': n_fuen}])
                    st.session_state.metricas_cfg = pd.concat([st.session_state.metricas_cfg, n_df], ignore_index=True); st.rerun()
            
            if not df_cfg.empty:
                st.markdown("**TABLA DE MÉTRICAS CREADAS**")
                st.markdown(generar_tabla_cife(df_cfg), unsafe_allow_html=True)

# ==========================================
# 7. MATRIZ GENERAL Y FINANZAS
# ==========================================
elif st.session_state.vista_actual == 'main':
    # Listas Dinámicas
    exist_divs = sorted(st.session_state.proyectos['Division'].dropna().unique().tolist())
    if "General" not in exist_divs: exist_divs.insert(0, "General")
    
    exist_ubis = sorted(st.session_state.proyectos['Ubicación'].dropna().unique().tolist())
    if not exist_ubis: exist_ubis = ["Lima", "Mala"]

    t_mat, t_vdc, t_con, t_fin, t_ope, t_cal, t_arc = st.tabs(["[ MATRIZ OPERACIONES ]", "[ VDC HUB ]", "[ BASE CONTRATISTAS ]", "[ FINANZAS Y LIQUIDACIÓN ]", "[ CONTROL OPERATIVO ]", "[ CALENDARIO ]", "[ ARCHIVO ]"])

    with t_mat:
        with st.popover("NUEVO PROYECTO"):
            with st.form("f_new_p", clear_on_submit=True):
                pn = st.text_input("Nombre de Proyecto")
                sel_div = st.selectbox("Carpeta", exist_divs + ["+ Crear Nueva Carpeta"])
                p_div = st.text_input("Nombre de Nueva Carpeta") if sel_div == "+ Crear Nueva Carpeta" else sel_div
                sel_ubi = st.selectbox("Ubicación", exist_ubis + ["+ Agregar Ubicación"])
                p_ubi = st.text_input("Nueva Ubicación") if sel_ubi == "+ Agregar Ubicación" else sel_ubi
                pe = st.selectbox("Líder Asignado", SOCIOS)
                pm = st.selectbox("Metodología", ["Tradicional", "VDC"])
                ps = st.selectbox("Estado Actual", status_proyectos)
                if st.form_submit_button("CONFIRMAR CREACIÓN"):
                    n_p = pd.DataFrame([{'Nombre': pn, 'Encargado': pe, 'Ubicación': p_ubi, 'Estado': ps, 'Inicio': fecha_hoy.strftime('%Y-%m-%d'), 'Fin': fecha_hoy.strftime('%Y-%m-%d'), 'Color': '#FFB300', 'Presupuesto': 0, 'Utilidades': 0, 'GG_Presupuesto': 0, 'Archivado': False, 'Metodologia': pm, 'Division': p_div}])
                    st.session_state.proyectos = pd.concat([st.session_state.proyectos, n_p], ignore_index=True); st.rerun()

        st.divider()
        p_vis = st.session_state.proyectos[st.session_state.proyectos['Archivado'] != True].copy()
        
        if 'Division' not in p_vis.columns: p_vis['Division'] = "General"
        p_vis['Division'] = p_vis['Division'].fillna("General").replace("", "General")
        
        divisiones = sorted(p_vis['Division'].unique().tolist())
        if not divisiones: divisiones = ["General"]
        
        tabs_div = st.tabs([f"[ CARPETA: {d.upper()} ]" for d in divisiones])
        
        for t_div, d_name in zip(tabs_div, divisiones):
            with t_div:
                p_div = p_vis[p_vis['Division'] == d_name]
                
                for est in status_proyectos:
                    est_clean = est.split(" ", 1)[-1] if " " in est else est
                    p_est = p_div[p_div['Estado'].astype(str).str.contains(est_clean, case=False, na=False)]
                    
                    if not p_est.empty:
                        st.markdown(f"<h4 style='color:#cbd5e1; font-family:monospace; margin-top:20px; border-bottom:1px solid #1e293b; padding-bottom:5px;'>ESTADO: {est.upper()}</h4>", unsafe_allow_html=True)
                        
                        for idx_p, proy in p_est.iterrows():
                            t_p = st.session_state.tasks[st.session_state.tasks['Proyecto'] == proy['Nombre']]
                            completadas = t_p['Estado'].astype(str).str.contains('Completado', case=False, na=False)
                            ava = f"{int((completadas.sum() / len(t_p)) * 100)}%" if len(t_p) > 0 else "0%"
                            
                            lbl_m = "[VDC]" if proy.get('Metodologia') == 'VDC' else ""
                            st_col = "#FFB300" if "En Proceso" in str(proy['Estado']) else "#475569"
                            tit = f"> PROYECTO: {str(proy['Nombre']).upper()} {lbl_m} | LÍDER: {proy.get('Encargado', 'N/A')} | AVANCE: {ava}"
                            
                            with st.expander(tit, expanded=False):
                                st.markdown(f"<div style='border-left: 2px solid {st_col}; padding-left: 20px; margin-bottom: 20px;'>", unsafe_allow_html=True)
                                cb1, cb2, cb3, cb4, _ = st.columns([2, 1.5, 1.5, 1.5, 3.5])
                                
                                if cb1.button("DASHBOARD FINANCIERO", key=f"d_{idx_p}"): st.session_state.proy_activo = proy['Nombre']; st.session_state.vista_actual = 'dashboard'; st.rerun()
                                
                                with cb2.popover("INFO"):
                                    with st.form(f"e_{idx_p}"):
                                        n_n = st.text_input("Identificador", value=proy['Nombre'])
                                        
                                        sel_d = st.selectbox("Carpeta", exist_divs + ["+ Crear Nueva Carpeta"], index=exist_divs.index(proy.get('Division', 'General')) if proy.get('Division', 'General') in exist_divs else 0)
                                        n_div = st.text_input("Nombre de Nueva Carpeta") if sel_d == "+ Crear Nueva Carpeta" else sel_d
                                        
                                        sel_u = st.selectbox("Ubicación", exist_ubis + ["+ Agregar Ubicación"], index=exist_ubis.index(proy.get('Ubicación', 'Lima')) if proy.get('Ubicación', 'Lima') in exist_ubis else 0)
                                        n_ubi = st.text_input("Nueva Ubicación") if sel_u == "+ Agregar Ubicación" else sel_u

                                        n_m = st.selectbox("Marco de Trabajo", ["Tradicional", "VDC"], index=0 if proy.get('Metodologia') == "Tradicional" else 1)
                                        curr_est = proy['Estado'] if proy['Estado'] in status_proyectos else [s for s in status_proyectos if est_clean in s][0]
                                        n_s = st.selectbox("Estatus", status_proyectos, index=status_proyectos.index(curr_est))
                                        
                                        f_i, f_f = st.columns(2)
                                        d_i = f_i.date_input("Inicio", value=pd.to_datetime(proy.get('Inicio', fecha_hoy)).date())
                                        d_f = f_f.date_input("Fin", value=pd.to_datetime(proy.get('Fin', fecha_hoy)).date())
                                        v_p = st.number_input("Ppto Venta", value=float(proy.get('Presupuesto', 0)))
                                        v_u = st.number_input("Utilidad Meta", value=float(proy.get('Utilidades', 0)))
                                        v_g = st.number_input("Ppto GG", value=float(proy.get('GG_Presupuesto', 0)))
                                        
                                        if st.form_submit_button("ACTUALIZAR PARAMETROS"):
                                            st.session_state.proyectos.at[idx_p, 'Nombre'], st.session_state.proyectos.at[idx_p, 'Metodologia'] = n_n, n_m
                                            st.session_state.proyectos.at[idx_p, 'Division'], st.session_state.proyectos.at[idx_p, 'Ubicación'] = n_div, n_ubi
                                            st.session_state.proyectos.at[idx_p, 'Estado'], st.session_state.proyectos.at[idx_p, 'Inicio'], st.session_state.proyectos.at[idx_p, 'Fin'] = n_s, d_i.strftime('%Y-%m-%d'), d_f.strftime('%Y-%m-%d')
                                            st.session_state.proyectos.at[idx_p, 'Presupuesto'], st.session_state.proyectos.at[idx_p, 'Utilidades'], st.session_state.proyectos.at[idx_p, 'GG_Presupuesto'] = v_p, v_u, v_g
                                            st.rerun()
                                            
                                if cb3.button("ARCHIVAR", key=f"a_{idx_p}", type="primary"): 
                                    st.session_state.proyectos.at[idx_p, 'Archivado'] = True
                                    st.rerun()
                                
                                with cb4.popover("AGREGAR PARTIDA"):
                                    with st.form(f"ap_{idx_p}"):
                                        n_pa = st.text_input("Código/Nombre Partida")
                                        if st.form_submit_button("CREAR") and n_pa:
                                            st.session_state.partidas = pd.concat([st.session_state.partidas, pd.DataFrame([{'Proyecto': proy['Nombre'], 'Nombre_Partida': n_pa}])], ignore_index=True)
                                            st.session_state.p_info = pd.concat([st.session_state.p_info, pd.DataFrame([{'Proyecto': proy['Nombre'], 'Nombre_Partida': n_pa, 'Monto_Pactado': 0.0}])], ignore_index=True); st.rerun()

                                st.markdown("</div>", unsafe_allow_html=True)

                                # TABLA DE MATERIALES
                                st.markdown("<h4 style='color:#FFB300; font-family:monospace; margin-top:20px;'>LOGÍSTICA DE MATERIALES</h4>", unsafe_allow_html=True)
                                df_mat = st.session_state.materiales[st.session_state.materiales['Proyecto'] == proy['Nombre']]
                                df_mat_edit = df_mat.drop(columns=['Proyecto', 'ID'])
                                for c in ['Material', 'Cantidad', 'Unidad', 'Ppto_Estimado', 'Ppto_Real', 'Proveedor']:
                                    if c not in df_mat_edit.columns: df_mat_edit[c] = ""
                                
                                upd_mat = st.data_editor(
                                    df_mat_edit, use_container_width=True, hide_index=True, num_rows="dynamic", key=f"m_{idx_p}",
                                    column_config={"Cantidad": st.column_config.NumberColumn("Cant."), "Unidad": st.column_config.SelectboxColumn("Und", options=['und', 'kg', 'm2', 'm3', 'glb', 'm', 'bolsa'])}
                                )
                                if df_mat_edit.astype(str).to_dict() != upd_mat.astype(str).to_dict():
                                    st.session_state.materiales = st.session_state.materiales[st.session_state.materiales['Proyecto'] != proy['Nombre']]
                                    n_m = upd_mat.copy(); n_m['Proyecto'] = proy['Nombre']; n_m['ID'] = [datetime.now().timestamp() + x for x in range(len(n_m))]
                                    st.session_state.materiales = pd.concat([st.session_state.materiales, n_m[cols_mat]], ignore_index=True); st.rerun()

                                # TAREAS Y PARTIDAS
                                parts = st.session_state.partidas[st.session_state.partidas['Proyecto'] == proy['Nombre']]
                                for _, part in parts.iterrows():
                                    p_nom = part['Nombre_Partida']
                                    st.markdown(f"<hr><h5 style='color:#cbd5e1; font-family:monospace;'>SECCIÓN: {p_nom.upper()}</h5>", unsafe_allow_html=True)
                                    
                                    df_pactado = st.session_state.p_info[(st.session_state.p_info['Proyecto'] == proy['Nombre']) & (st.session_state.p_info['Nombre_Partida'] == p_nom)]
                                    monto_pactado = float(df_pactado['Monto_Pactado'].iloc[0]) if not df_pactado.empty else 0.0
                                    df_pagos_p = st.session_state.pagos[(st.session_state.pagos['Proyecto'] == proy['Nombre']) & (st.session_state.pagos['Partida'] == p_nom)]
                                    monto_pagado = pd.to_numeric(df_pagos_p['Monto'], errors='coerce').sum() if not df_pagos_p.empty else 0.0
                                    saldo = monto_pactado - monto_pagado
                                    col_s = '#10b981' if saldo >= 0 else '#ef4444'
                                    
                                    cf1, cf2 = st.columns([2, 8])
                                    with cf1.popover("AJUSTAR PRESUPUESTO"):
                                        with st.form(f"pact_{idx_p}_{p_nom}"):
                                            n_pac = st.number_input("Pactado (S/)", value=monto_pactado)
                                            if st.form_submit_button("FIJAR"):
                                                if df_pactado.empty: st.session_state.p_info = pd.concat([st.session_state.p_info, pd.DataFrame([{'Proyecto': proy['Nombre'], 'Nombre_Partida': p_nom, 'Monto_Pactado': n_pac}])], ignore_index=True)
                                                else: st.session_state.p_info.at[df_pactado.index[0], 'Monto_Pactado'] = n_pac
                                                st.rerun()
                                    cf2.markdown(f"**Pactado:** S/{monto_pactado:,.2f} | **Pagado:** S/{monto_pagado:,.2f} | **Saldo:** <span style='color:{col_s};'>S/{saldo:,.2f}</span>", unsafe_allow_html=True)

                                    mask = (st.session_state.tasks['Proyecto'] == proy['Nombre']) & (st.session_state.tasks['Partida'] == p_nom)
                                    df_v = st.session_state.tasks[mask].drop(columns=['Proyecto', 'Partida']).reset_index(drop=True)
                                    for c in ['Tarea', 'Especialidad', 'Contratista', 'Estado', 'Causa_Cumplimiento', 'Dependencia', 'Notas']:
                                        if c in df_v.columns: df_v[c] = df_v[c].fillna("").astype(str).replace('nan', '')
                                    for c in ['Culpa_Contratista', 'Permitir_Cruce']:
                                        if c in df_v.columns: df_v[c] = df_v[c].apply(lambda x: str(x).strip().lower() in ['true', '1', 'verdadero', 't', 'y']).astype(bool)
                                    for c in ['Inicio', 'Fin']:
                                        if c in df_v.columns: df_v[c] = pd.to_datetime(df_v[c], errors='coerce').dt.date
                                    if 'Orden' in df_v.columns: df_v['Orden'] = pd.to_numeric(df_v['Orden'], errors='coerce').fillna(0).astype(int)
                                    df_v = df_v.sort_values(by='Inicio', na_position='last').reset_index(drop=True)

                                    upd_t = st.data_editor(
                                        df_v, use_container_width=True, hide_index=True, num_rows="dynamic", key=f"t_{idx_p}_{p_nom}",
                                        column_config={
                                            "Especialidad": st.column_config.SelectboxColumn(options=extraer_esp()),
                                            "Contratista": st.column_config.SelectboxColumn(options=st.session_state.maestro['ID_Contratista'].tolist()),
                                            "Estado": st.column_config.SelectboxColumn(options=status_tasks),
                                            "Inicio": st.column_config.DateColumn("Inicio", format="DD/MM/YYYY"),
                                            "Fin": st.column_config.DateColumn("Fin", format="DD/MM/YYYY")
                                        }
                                    )
                                    
                                    if st.button("ASISTENTE AI", key=f"ai_{proy['Nombre']}_{p_nom}"):
                                        for _, row in upd_t.iterrows():
                                            if pd.notna(row['Especialidad']) and row['Especialidad'] != "Ninguna":
                                                sug = sugerir_contratista(row['Especialidad'], proy.get('Ubicación', 'Lima'), row.get('Inicio'), row.get('Fin'))
                                                if sug: st.success(f"{row.get('Tarea')}: {sug}")

                                    if df_v.astype(str).to_dict() != upd_t.astype(str).to_dict():
                                        st.session_state.tasks = st.session_state.tasks[~mask]
                                        n_t = upd_t.copy(); n_t['Proyecto'] = proy['Nombre']; n_t['Partida'] = p_nom
                                        for c in cols_tasks:
                                            if c not in n_t.columns: n_t[c] = None
                                        st.session_state.tasks = pd.concat([st.session_state.tasks, n_t[cols_tasks]], ignore_index=True); st.rerun()

    with t_vdc:
        st.markdown("<h3 class='vdc-hub-title'>ENGINEERING CONSOLE (VDC HUB)</h3>", unsafe_allow_html=True)
        st.divider()
        v_list = st.session_state.proyectos[(st.session_state.proyectos['Archivado'] != True) & (st.session_state.proyectos['Metodologia'] == 'VDC')]
        
        if v_list.empty: st.info("No hay frentes de trabajo bajo metodología VDC activa.")
        else:
            cv = st.columns(3)
            for idx, (_, vp) in enumerate(v_list.iterrows()):
                with cv[idx % 3].container(border=True):
                    st.markdown(f"<h4 style='color:#FFB300; font-family:monospace; margin:0;'>{vp['Nombre']}</h4>", unsafe_allow_html=True)
                    st.markdown("<small style='color:#94a3b8;'>Framework & Metrics</small>", unsafe_allow_html=True)
                    if st.button("ACCEDER A HUB VDC", key=f"hub_{idx}", use_container_width=True):
                        st.session_state.vdc_proy_activo = vp['Nombre']
                        st.session_state.vista_actual = 'vdc_hub'; st.rerun()

    with t_con:
        st.markdown("### DIRECTORIO OPERATIVO DE CONTRATISTAS")
        df_r = st.session_state.maestro.copy()
        
        df_r['Estatus'] = df_r['ID_Contratista'].map(estado_dinamico).fillna("Disponible")
        df_r['Capacidad (7D)'] = df_r['ID_Contratista'].map(carga_dinamica).fillna("Libre")
        df_r['Rating_Interno'] = [calcular_rating(n) for n in df_r['ID_Contratista']]
        
        editado = st.data_editor(
            df_r[['ID_Contratista', 'Especialidad', 'Ubicación_Base', 'Estatus', 'Capacidad (7D)', 'Rating_Interno', 'Notas']], 
            use_container_width=True, hide_index=True,
            column_config={"Estatus": st.column_config.Column(disabled=True), "Capacidad (7D)": st.column_config.Column(disabled=True), "Rating_Interno": st.column_config.Column(disabled=True)}
        )
        st.session_state.maestro = editado[['ID_Contratista', 'Especialidad', 'Ubicación_Base', 'Notas']]

        st.divider()
        st.markdown("#### BITÁCORA DE MAESTROS")
        if not df_r.empty:
            c_nota_sel = st.selectbox("Seleccionar Maestro:", df_r['ID_Contratista'].tolist())
            idx_c = st.session_state.maestro[st.session_state.maestro['ID_Contratista'] == c_nota_sel].index[0]
            notas_c = st.session_state.maestro.at[idx_c, 'Notas']
            
            with st.container(border=True):
                if pd.notna(notas_c) and str(notas_c).strip() != "":
                    html_notas = str(notas_c).replace("[+]", "<span style='color:#10b981;'>[+]</span>").replace("[-]", "<span style='color:#ef4444;'>[-]</span>")
                    st.markdown(f"<div style='font-family:monospace;'>{html_notas}</div>", unsafe_allow_html=True)
                else: st.info("Sin historial de reportes.")
                
            n_nota_c = st.text_input(f"Añadir reporte sobre {c_nota_sel}:")
            cb1, cb2, _ = st.columns([2, 2, 6])
            
            if cb1.button("REPORTE POSITIVO (+)") and n_nota_c:
                n_lin = f"**[{fecha_hoy.strftime('%d/%m %H:%M')}]** [+] {n_nota_c}"
                st.session_state.maestro.at[idx_c, 'Notas'] = f"{notas_c}\n<br>{n_lin}" if pd.notna(notas_c) and str(notas_c).strip() != "" else n_lin
                st.rerun()
            if cb2.button("REPORTE NEGATIVO (-)") and n_nota_c:
                n_lin = f"**[{fecha_hoy.strftime('%d/%m %H:%M')}]** [-] {n_nota_c}"
                st.session_state.maestro.at[idx_c, 'Notas'] = f"{notas_c}\n<br>{n_lin}" if pd.notna(notas_c) and str(notas_c).strip() != "" else n_lin
                st.rerun()

        st.divider()
        st.markdown("#### CRONOGRAMA DE ASIGNACIONES")
        df_tasks_all = st.session_state.tasks.copy().dropna(subset=['Inicio', 'Fin', 'Contratista'])
        df_tasks_all = df_tasks_all[df_tasks_all['Contratista'].astype(str).str.strip() != '']
        if not df_tasks_all.empty:
            df_tasks_all['Inicio'] = pd.to_datetime(df_tasks_all['Inicio'])
            df_tasks_all['Fin_Visual'] = pd.to_datetime(df_tasks_all['Fin'])
            mask_1day_c = df_tasks_all['Inicio'].dt.date == df_tasks_all['Fin_Visual'].dt.date
            df_tasks_all.loc[mask_1day_c, 'Fin_Visual'] = df_tasks_all['Fin_Visual'] + timedelta(days=1)
            
            chart_c = alt.Chart(df_tasks_all).mark_bar(cornerRadius=2).encode(
                x=alt.X('Inicio:T', title='Fechas', axis=alt.Axis(gridColor='#1e293b', domainColor='#1e293b', format='%d %b')), 
                x2='Fin_Visual:T', 
                y=alt.Y('Contratista:N', sort='x', title='', axis=alt.Axis(labelColor='#cbd5e1')),
                color=alt.Color('Proyecto:N', scale=alt.Scale(scheme='set2')), 
                tooltip=['Contratista', 'Proyecto', 'Partida', 'Tarea', 'Inicio', 'Fin']
            )
            linea_hoy_c = alt.Chart(df_hoy).mark_rule(color='#ffffff', strokeWidth=2).encode(x='Hoy:T')
            gantt_final_c = alt.layer(chart_c, linea_hoy_c).properties(height=max(300, len(df_tasks_all['Contratista'].unique()) * 40)).configure_view(strokeOpacity=0).configure_axis(grid=True).interactive(bind_y=False)
            st.altair_chart(gantt_final_c, use_container_width=True)

    with t_fin:
        st.markdown("### CONSOLIDADO FINANCIERO Y LIQUIDACIÓN")
        
        t_presupuesto = pd.to_numeric(st.session_state.proyectos['Presupuesto'], errors='coerce').sum()
        t_gg_presup = pd.to_numeric(st.session_state.proyectos['GG_Presupuesto'], errors='coerce').sum()
        t_gg_real = pd.to_numeric(st.session_state.gg_log['Monto'], errors='coerce').sum() if not st.session_state.gg_log.empty else 0
        t_pagado_total = pd.to_numeric(st.session_state.pagos['Monto'], errors='coerce').sum() if not st.session_state.pagos.empty else 0.0
        t_saldo_ppto = t_presupuesto - t_pagado_total
        
        t_utilidad_neta = 0
        datos_tabla = []
        df_ing = st.session_state.ingresos_socios.copy()
        
        for _, p in st.session_state.proyectos[st.session_state.proyectos['Archivado'] != True].iterrows():
            gg_p_real = pd.to_numeric(st.session_state.gg_log[st.session_state.gg_log['Proyecto'] == p['Nombre']]['Monto'], errors='coerce').sum() if not st.session_state.gg_log.empty else 0
            
            util_meta = float(p.get('Utilidades', 0))
            if not df_ing.empty:
                s_ing_p = df_ing[(df_ing['Proyecto'] == p['Nombre']) & (df_ing['Categoria'] == 'Utilidades')]
                util_real_p = pd.to_numeric(s_ing_p['Monto'], errors='coerce').sum()
            else: util_real_p = 0.0
            
            t_utilidad_neta += util_real_p
            
            pagos_proy = st.session_state.pagos[st.session_state.pagos['Proyecto'] == p['Nombre']]
            total_pagado_proy = pd.to_numeric(pagos_proy['Monto'], errors='coerce').sum() if not pagos_proy.empty else 0.0
            saldo_proy = float(p.get('Presupuesto', 0)) - total_pagado_proy
            
            datos_tabla.append({"Proyecto": p['Nombre'], "Ppto Venta": f"S/ {float(p.get('Presupuesto', 0)):,.2f}", "Ppto Pagado": f"S/ {total_pagado_proy:,.2f}", "Saldo Restante": f"S/ {saldo_proy:,.2f}", "GG Límite": f"S/ {float(p.get('GG_Presupuesto', 0)):,.2f}", "GG Ejecutado": f"S/ {gg_p_real:,.2f}", "Utilidad Esperada": f"S/ {util_meta:,.2f}", "Utilidades": f"S/ {util_real_p:,.2f}"})
            
        mf1, mf2, mf3, mf4, mf5 = st.columns(5)
        mf1.markdown(f"<div class='metric-card'><h4>Total Ventas</h4><h2>S/ {t_presupuesto:,.2f}</h2></div>", unsafe_allow_html=True)
        mf2.markdown(f"<div class='metric-card'><h4>Pagos Totales (Salidas)</h4><h2 style='color:#FFB300;'>S/ {t_pagado_total:,.2f}</h2></div>", unsafe_allow_html=True)
        mf3.markdown(f"<div class='metric-card'><h4>Saldo (A favor)</h4><h2 style='color:#FFB300;'>S/ {t_saldo_ppto:,.2f}</h2></div>", unsafe_allow_html=True)
        mf4.markdown(f"<div class='metric-card'><h4>Gastos Generales Ejecutados</h4><h2>S/ {t_gg_real:,.2f} <small style='font-size:12px; color:#64748b;'>/ Límite S/ {t_gg_presup:,.2f}</small></h2></div>", unsafe_allow_html=True)
        
        color_u_total = "#10b981" if t_utilidad_neta >= 0 else "#ef4444"
        mf5.markdown(f"<div class='metric-card'><h4>Utilidad Neta Global</h4><h2 style='color: {color_u_total};'>S/ {t_utilidad_neta:,.2f}</h2></div>", unsafe_allow_html=True)
        
        st.divider()
        if datos_tabla: 
            df_export = pd.DataFrame(datos_tabla)
            st.dataframe(df_export, use_container_width=True, hide_index=True)
            
            # Exportador de consolidado financiero
            csv_data = df_export.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 EXPORTAR CONSOLIDADO A CSV",
                data=csv_data,
                file_name=f"consolidado_financiero_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        st.divider()
        st.markdown("#### BALANCE DE INGRESOS")
        with st.form("f_ing", clear_on_submit=True):
            i1, i2, i3, i4 = st.columns([3, 2, 2, 2])
            i_proy = i1.selectbox("Obra", ["General"] + p_vis['Nombre'].tolist())
            i_socio = i2.selectbox("Receptor", SOCIOS)
            i_cat = i3.selectbox("Tipo de Ingreso", ["Gastos Generales", "Utilidades"])
            i_m = i4.number_input("Monto (S/)", min_value=0.0)
            if st.form_submit_button("INGRESAR CAPITAL A CAJA") and i_m > 0:
                n_ing = pd.DataFrame([{'ID': datetime.now().timestamp(), 'Fecha': fecha_hoy.strftime("%d/%m"), 'Proyecto': i_proy, 'Socio': i_socio, 'Categoria': i_cat, 'Monto': i_m, 'Notas': ''}])
                st.session_state.ingresos_socios = pd.concat([st.session_state.ingresos_socios, n_ing], ignore_index=True); st.rerun()

        bal_data = []
        df_gg = st.session_state.gg_log.copy()
        
        for s in SOCIOS:
            gg_gast = pd.to_numeric(df_gg[df_gg['Responsable'].astype(str).str.lower() == s.lower()]['Monto'], errors='coerce').sum() if not df_gg.empty else 0.0
            if not df_ing.empty:
                s_ing = df_ing[df_ing['Socio'].astype(str).str.lower() == s.lower()]
                gg_ing = pd.to_numeric(s_ing[s_ing['Categoria'] == 'Gastos Generales']['Monto'], errors='coerce').sum()
                ut_ing = pd.to_numeric(s_ing[s_ing['Categoria'] == 'Utilidades']['Monto'], errors='coerce').sum()
            else: gg_ing, ut_ing = 0.0, 0.0
            bal_data.append({"Socio": s, "Fondo GG Recibido": f"S/ {gg_ing:,.2f}", "GG Gastado (Salidas)": f"S/ {gg_gast:,.2f}", "Balance GG": f"S/ {gg_ing - gg_gast:,.2f}", "Utilidades Cobradas": f"S/ {ut_ing:,.2f}"})
            
        df_bal = pd.DataFrame(bal_data)
        st.dataframe(df_bal, use_container_width=True, hide_index=True)
        
        # Exportador de balance de socios
        csv_bal = df_bal.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 EXPORTAR BALANCE DE SOCIOS A CSV",
            data=csv_bal,
            file_name=f"balance_socios_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        # Algoritmo de Compensación Dinámico
        if len(SOCIOS) == 2:
            s1, s2 = SOCIOS[0], SOCIOS[1]
            gg_s1 = pd.to_numeric(df_gg[df_gg['Responsable'].astype(str).str.lower() == s1.lower()]['Monto'], errors='coerce').sum() if not df_gg.empty else 0.0
            gg_s2 = pd.to_numeric(df_gg[df_gg['Responsable'].astype(str).str.lower() == s2.lower()]['Monto'], errors='coerce').sum() if not df_gg.empty else 0.0
            diff = abs(gg_s1 - gg_s2) / 2
            if gg_s1 > gg_s2: msg = f"<div style='border: 1px solid #3b82f6; padding: 12px; color: #60a5fa; font-weight: bold; text-align:center;'>LIQUIDACIÓN AUTOMÁTICA: {s2} debe compensar S/ {diff:,.2f} a {s1}.</div>"
            elif gg_s2 > gg_s1: msg = f"<div style='border: 1px solid #10b981; padding: 12px; color: #34d399; font-weight: bold; text-align:center;'>LIQUIDACIÓN AUTOMÁTICA: {s1} debe compensar S/ {diff:,.2f} a {s2}.</div>"
            else: msg = f"<div style='border: 1px solid #94a3b8; padding: 12px; color: #94a3b8; font-weight: bold; text-align:center;'>LIQUIDACIÓN AUTOMÁTICA: Gastos perfectamente balanceados (S/ 0.00).</div>"
            st.markdown(msg, unsafe_allow_html=True)
        elif len(SOCIOS) > 2:
            total_gg_socios = []
            for s in SOCIOS:
                spent = pd.to_numeric(df_gg[df_gg['Responsable'].astype(str).str.lower() == s.lower()]['Monto'], errors='coerce').sum() if not df_gg.empty else 0.0
                total_gg_socios.append(spent)
            avg_spent = sum(total_gg_socios) / len(SOCIOS)
            msg = "<div style='border: 1px solid #1e293b; padding: 15px; color: #cbd5e1; font-family: sans-serif; font-size:13px; border-radius:6px; background-color:#0d1424;'>"
            msg += f"<h5 style='color:#FFB300; margin-top:0; margin-bottom:10px;'>LIQUIDACIÓN DE GASTOS GENERALES</h5>"
            msg += f"<b>Promedio de Gasto por Socio:</b> S/ {avg_spent:,.2f}<br><br>"
            for s, spent in zip(SOCIOS, total_gg_socios):
                diff = spent - avg_spent
                if diff > 0:
                    msg += f"• <b>{s}</b> gastó S/ {spent:,.2f} (<span style='color:#10b981;'>A favor: S/ {diff:,.2f}</span>)<br>"
                elif diff < 0:
                    msg += f"• <b>{s}</b> gastó S/ {spent:,.2f} (<span style='color:#ef4444;'>Debe compensar: S/ {abs(diff):,.2f}</span>)<br>"
                else:
                    msg += f"• <b>{s}</b> gastó S/ {spent:,.2f} (Completamente balanceado)<br>"
            msg += "</div>"
            st.markdown(msg, unsafe_allow_html=True)
        
        st.divider()
        st.markdown("#### AUDITORÍA: ENTRADAS VS SALIDAS GLOBALES")
        c_aud1, c_aud2 = st.columns(2)
        with c_aud1:
            st.markdown("##### Entradas (Ingresos Registrados)")
            if not df_ing.empty:
                ed_ing = st.data_editor(df_ing.drop(columns=['ID']), use_container_width=True, hide_index=True, num_rows="dynamic", key="ed_ingresos")
                if df_ing.drop(columns=['ID']).astype(str).to_dict() != ed_ing.astype(str).to_dict():
                    ed_ing['ID'] = [datetime.now().timestamp() + i for i in range(len(ed_ing))]
                    st.session_state.ingresos_socios = ed_ing[cols_ingresos]; st.rerun()
            else: st.info("Sin registros.")
        with c_aud2:
            st.markdown("##### Salidas (Gastos Generales Ejecutados)")
            if not df_gg.empty: st.dataframe(df_gg, use_container_width=True, hide_index=True)
            else: st.info("Sin registros.")

    with t_ope:
        st.markdown("<h3 style='color:#FFB300; font-family:monospace;'>OPERATIONS COMMAND CENTER</h3>", unsafe_allow_html=True)
        st.divider()
        co1, co2, co3 = st.columns([1.2, 1, 1])

        with co1:
            st.markdown("#### LOGÍSTICA DIARIA")
            with st.popover("NUEVO REQUERIMIENTO"):
                with st.form("n_td", clear_on_submit=True):
                    c1, c2 = st.columns(2)
                    t_p = c1.selectbox("Asignar Obra", ["General"] + p_vis['Nombre'].tolist())
                    t_r = c2.selectbox("Delegar a", SOCIOS)
                    t_cat = st.selectbox("Clasificación", ["Compras", "Pagos", "Proveedores", "Coordinación"])
                    t_txt = st.text_input("Detalle de Actividad")
                    if st.form_submit_button("REGISTRAR ACTIVIDAD") and t_txt:
                        n_i = pd.DataFrame([{'ID': datetime.now().timestamp(), 'Proyecto': t_p, 'Categoria': t_cat, 'Tarea': t_txt, 'Responsable': t_r, 'Check': False}])
                        st.session_state.todo_list = pd.concat([st.session_state.todo_list, n_i], ignore_index=True); st.rerun()

            for i, row in st.session_state.todo_list.iterrows():
                if not row.get('Check', False):
                    ci, cb = st.columns([8.5, 1.5])
                    
                    # Estilo de tag de responsable dinámico
                    try:
                        idx_s = [s.lower() for s in SOCIOS].index(str(row['Responsable']).lower())
                    except:
                        idx_s = 0
                    colors_tag = [
                        "background-color: #1e3a8a; color: #bfdbfe;",
                        "background-color: #14532d; color: #bbf7d0;",
                        "background-color: #581c87; color: #f3e8ff;",
                        "background-color: #7c2d12; color: #ffedd5;"
                    ]
                    style_tag = colors_tag[idx_s % len(colors_tag)]
                    
                    ci.markdown(f"<div style='background:#0d1424; padding:10px; border:1px solid #1e293b; border-radius:2px; margin-bottom:5px;'><b style='color:#cbd5e1;'>[{row['Categoria']}]</b> {row['Tarea']}<br><span style='{style_tag} padding: 2px 8px; border-radius: 2px; font-size: 10px; font-weight: bold; font-family: monospace;'>USR: {str(row['Responsable']).upper()}</span> <span style='color:#FFB300; font-family:monospace; margin-left:10px;'>PRY: {row['Proyecto']}</span></div>", unsafe_allow_html=True)
                    if cb.button("LISTO", key=f"c_{row['ID']}", use_container_width=True):
                        st.session_state.todo_list = st.session_state.todo_list.drop(i).reset_index(drop=True)
                        guardar_tabla(st.session_state.todo_list, 'logistica')
                        st.cache_data.clear()
                        st.rerun()

        with co2:
            st.markdown("#### EN EJECUCIÓN (HOY)")
            if not df_tareas_activas.empty:
                t_hoy = df_tareas_activas[(df_tareas_activas['Inicio_DT'] <= fecha_hoy) & (df_tareas_activas['Fin_DT'] >= fecha_hoy)]
                if not t_hoy.empty:
                    for p_n in t_hoy['Proyecto'].unique():
                        st.markdown(f"<div class='proj-label'>{p_n}</div>", unsafe_allow_html=True)
                        for _, t in t_hoy[t_hoy['Proyecto'] == p_n].iterrows():
                            c_n = str(t.get('Contratista', 'N/A')).strip()
                            if c_n.lower() in ['nan', 'none', '']: c_n = 'SIN ASIGNAR'
                            st.markdown(f"<div style='border-left: 2px solid #FFB300; padding-left: 10px; margin-bottom:8px; background:#0d1424; padding:5px;'><b style='color:#cbd5e1;'>{t['Tarea']}</b><br><small style='color:#64748b; font-family:monospace;'>CONTRATISTA: {c_n}</small></div>", unsafe_allow_html=True)
                else: st.info("Sin registros de ejecución activa para hoy.")
            else: st.info("Cronograma vacío.")
            
        with co3:
            st.markdown("#### PRÓXIMOS ARRANQUES (7D)")
            if not df_tareas_activas.empty:
                lim_7d = fecha_hoy + timedelta(days=7)
                t_7 = df_tareas_activas[(df_tareas_activas['Inicio_DT'] > fecha_hoy) & (df_tareas_activas['Inicio_DT'] <= lim_7d)].sort_values('Inicio_DT')
                if not t_7.empty:
                    for p_n in t_7['Proyecto'].unique():
                        st.markdown(f"<div class='proj-label'>{p_n}</div>", unsafe_allow_html=True)
                        for _, t in t_7[t_7['Proyecto'] == p_n].iterrows():
                            c_n = str(t.get('Contratista', 'N/A')).strip()
                            f_s = t['Inicio_DT'].strftime('%d %b')
                            st.markdown(f"<div style='border-left: 2px solid #eab308; padding-left: 10px; margin-bottom:8px; background:#0d1424; padding:5px;'><b style='color:#cbd5e1;'>{t['Tarea']}</b><br><small style='color:#94a3b8; font-family:monospace;'>ARRANCA: {f_s} | CTR: {c_n}</small></div>", unsafe_allow_html=True)
                else: st.info("Sin arranques programados.")
            else: st.info("Cronograma vacío.")

    with t_cal:
        st.markdown("### LÍNEA DE TIEMPO TÁCTICA")
        c_n1, c_n2, c_n3 = st.columns([1, 2, 1])
        if c_n1.button("MES PREVIO"): st.session_state.cal_month_offset -= 1; st.rerun()
        if c_n3.button("SIGUIENTE MES"): st.session_state.cal_month_offset += 1; st.rerun()
            
        t_d = fecha_hoy + pd.DateOffset(months=st.session_state.cal_month_offset)
        meses_es = ["", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        c_n2.markdown(f"<h3 style='text-align:center; color:#FFB300; font-family:monospace;'>{meses_es[t_d.month].upper()} {t_d.year}</h3>", unsafe_allow_html=True)
        
        cal = calendar.monthcalendar(t_d.year, t_d.month)
        p_c = dict(zip(st.session_state.proyectos['Nombre'], st.session_state.proyectos['Color']))
        h_c = "<div class='calendar-container'>"
        for d in ["LUN", "MAR", "MIE", "JUE", "VIE", "SAB", "DOM"]: h_c += f"<div class='calendar-header-day'>{d}</div>"
            
        for w in cal:
            for d in w:
                if d == 0: h_c += "<div class='calendar-cell' style='background:transparent; border:none;'></div>"
                else:
                    c_dt = pd.to_datetime(f"{t_d.year}-{t_d.month:02d}-{d:02d}").date()
                    cls = "today" if c_dt == fecha_hoy.date() else ""
                    h_c += f"<div class='calendar-cell {cls}'><div class='calendar-cell-date'>{d}</div>"
                    if not df_tareas_activas.empty:
                        t_t = df_tareas_activas[(df_tareas_activas['Inicio_DT'].dt.date <= c_dt) & (df_tareas_activas['Fin_DT'].dt.date >= c_dt)]
                        for _, t in t_t.iterrows():
                            c = p_c.get(t['Proyecto'], '#3b82f6')
                            h_c += f"<div class='cal-task-item' style='background:{c}22; border-left: 2px solid {c}; color: {c};'>{str(t.get('Tarea'))[:15]}</div>"
                    h_c += "</div>"
        st.markdown(h_c + "</div>", unsafe_allow_html=True)

    with t_arc:
        st.markdown("### BÓVEDA DE PROYECTOS HISTÓRICOS")
        df_a = st.session_state.proyectos[st.session_state.proyectos['Archivado'] == True]
        if not df_a.empty:
            for idx, r in df_a.iterrows():
                with st.container(border=True):
                    ca1, ca2, ca3 = st.columns([6, 2, 2])
                    ca1.markdown(f"**{r['Nombre']}** | Metodología: {r.get('Metodologia', 'N/A')}")
                    if ca2.button("RESTAURAR", key=f"rs_{idx}", use_container_width=True): st.session_state.proyectos.at[idx, 'Archivado'] = False; st.rerun()
                    if ca3.button("PURGAR", key=f"dl_{idx}", type="primary", use_container_width=True): st.session_state.proyectos = st.session_state.proyectos.drop(idx); st.rerun()
        else: st.info("Archivo histórico vacío.")
