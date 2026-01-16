import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from pathlib import Path
from datetime import datetime, timezone
import pytz

ACTIVITIES_RT = {
    "HLD_review-Total physical sites": 0.5,
    "Site_config-Total DUs": 0.25,
    "Documentation-Total DUs": 0.3,
    "ETM-Total DUs": 0.8,
    "Support_site_visit-Total DUs": 1,
    "LLD-Total boards (no control/aux/cross-conect boards)": 0.08,
    "RFC_Daytime-Subrack expansion": 2,
    "Daytime_task-Subrack expansion": 1,
    "RFC_Daytime-New NEs": 2,
    "Daytime_task-New NEs": 4,
    "Minutegram-Software upgrade of existing NEs": 2,
    "RFC-Software upgrade of existing NEs": 4,
    "MW-Software upgrade of existing NEs": 8,
    "Documentation-New client service": 1,
    "Minutegram-New lambda (ASON)": 2,
    "RFC-New lambda (ASON)": 2,
    "Precheck-New lambda (ASON)": 1.5,
    "MW-New lambda (ASON)": 8,
    "Minutegram-New lambda (traditional)": 2,
    "RFC-New lambda (traditional)": 2,
    "Precheck-New lambda (traditional)": 1.5,
    "MW-New lambda (traditional)": 8,
    "Route_Analysis-SDH client service migration": 0.06,
    "Minutegram-SDH client service migration": 8,
    "RFC-SDH client service migration": 4,
    "Precheck-SDH client service migration": 1.5,
    "MW-SDH client service migration": 8,
    "Documentation-New fiber link": 1,
    "Minutegram-ZTE link swap": 5,
    "RFC-ZTE link swap": 5,
    "MW-ZTE link swap": 8,
    "Documentation-ZTE link swap": 1,
    "Site_check-ZTE link swap": 2,
    "Minutegram-Link swap": 5,
    "RFC-Link swap": 5,
    "MW-Link swap": 8,
    "Site_check-Link swap": 2,
    "Minutegram-Control/Cross-connect board swap": 3,
    "RFC-Control/Cross-connect board swap": 2,
    "Precheck-Control/Cross-connect board swap": 0.5,
    "MW-Control/Cross-connect board swap": 8,
    "Minutegram-OLA to ROADM": 5,
    "RFC-OLA to ROADM": 5,
    "MW-OLA to ROADM": 8,
    "Site_check-OLA to ROADM": 2,
    "Minutegram-Node insertion": 5,
    "RFC-Node insertion": 5,
    "MW-Node insertion": 8,
    "Site_check-Node insertion": 2,
    "Minutegram-FOADM to ROADM": 2.5,
    "RFC-FOADM to ROADM": 2.5,
    "MW-FOADM to ROADM": 8,
    "Site_check-FOADM to ROADM": 2,
    "Minutegram-Line port optimization (ASON)": 2,
    "RFC-Line port optimization (ASON)": 2,
    "Precheck-Line port optimization (ASON)": 1.5,
    "MW-Line port optimization (ASON)": 8,
    "Minutegram-Line port optimization (traditional)": 2,
    "RFC-Line port optimization (traditional)": 2,
    "Precheck-Line port optimization (traditional)": 1.5,
    "MW-Line port optimization (traditional)": 8,
    "Minutegram-Tributary port optimization": 2,
    "RFC-Tributary port optimization": 2,
    "Precheck-Tributary port optimization": 1.5,
    "MW-Tributary port optimization": 8,
    "meeting-Account": 1,
    "meeting-Activity": 1,
    "meeting-Customer": 1,
    "meeting-Handshake MKT to DELIVERY meeting": 1,
    "meeting-Marketing": 1,
    "meeting-Meet follow-up Pending 1079": 1,
    "meeting-Meet follow-up Pending handshake from MKT to Delivery": 1,
    "meeting-PMO": 1,
    "meeting-Product": 1,
    "meeting-Rediseños de Producto": 1,
    "meeting-Reunion Seguimiento Tecnico": 1,
    "meeting-SDH client service migration": 1,
    "meeting-Trainnings": 1,
    "RFC-RFC review": 0.25,
    "ISDP-Update": 0.05
}


LOCAL_TZ = pytz.timezone("America/Bogota")

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="Control de Actividades", layout="wide")
st.markdown("""
<style>
body {font-family: 'Helvetica', sans-serif; background-color: #f7f9fb;}
.stButton>button {background-color: #1f77b4; color: white; border-radius: 8px;}
.stButton>button:hover {background-color: #145a86; color: white;}
.stMetric {background-color: #ffffff; border-radius: 10px; padding: 15px; box-shadow: 2px 2px 8px rgba(0,0,0,0.1);}
h1, h2, h3, h4 {color: #1f77b4;}
.stTextInput>div>input, .stSelectbox>div>div>div>select, .stNumberInput>div>input {
    border-radius:5px; padding:5px;
}
.stExpanderHeader {font-weight: bold; color:#1f77b4;}
</style>
""", unsafe_allow_html=True)
st.title("📈 Control de Actividades por TL")
st.markdown("Sistema de control de actividades semanales.")

st.sidebar.header("📂 Cargar archivo Excel")

uploaded_file = st.sidebar.file_uploader(
    "Suba el archivo de actividades",
    type=["xlsx"]
)

if uploaded_file is None:
    st.warning("Por favor cargue el archivo Excel para continuar.")
    st.stop()

df_all = pd.read_excel(uploaded_file)

# Normalizar nombres de columnas
df_all.columns = df_all.columns.str.strip().str.lower()

# Crear timestamp si no existe
if "timestamp" not in df_all.columns:
    df_all["timestamp"] = pd.Timestamp.now(tz="UTC")


required_cols = [
    "semana", "tl", "proyecto", "actividad",
    "cantidad","realtime_unitario", "realtime_total","status"
]


missing = [c for c in required_cols if c not in df_all.columns]
if missing:
    st.error(f"❌ El Excel no tiene estas columnas obligatorias: {missing}")
    st.stop()

df_all["cantidad"] = df_all["cantidad"].fillna(1).astype(int)

df_all["realtime"] = df_all["realtime_total"]

tl_list = sorted(df_all["tl"].dropna().unique().tolist())

activity_df = (
    df_all[["actividad", "realtime_unitario"]]
    .drop_duplicates()
)

activity_dict = dict(
    zip(activity_df["actividad"], activity_df["realtime_unitario"])
)


ADMIN_USER = "johan"
ADMIN_PASS = "12345"

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

# =========================
# DATA PATHS
# =========================
DATA_PATH = Path("data")
DATA_PATH.mkdir(exist_ok=True)

DB_FILE = DATA_PATH / "activities_log.csv"
ACT_FILE = DATA_PATH / "activities_master.csv"

# =========================
# PESTANAS PRINCIPALES
# =========================
main_tab = st.tabs(["📥 Registro TL","🔹 Administración"])

# ---------------------------
# PESTAÑA REGISTRO TL
# ---------------------------
with main_tab[0]:
    st.header("Registro de Actividades - TL")
    st.info(
        "📌 El registro de actividades se realiza directamente en el archivo Excel.\n\n"
        "Esta pestaña es solo informativa."
    )
    st.dataframe(df_all, use_container_width=True)
    
# ---------------------------
# PESTAÑA ADMINISTRACIÓN
# ---------------------------
with main_tab[1]:
    st.header("Administración de Actividades - Acceso restringido")
    if not st.session_state.is_admin:
        with st.expander("🔐 Ingrese credenciales"):
            user = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            if st.button("Ingresar"):
                if user==ADMIN_USER and password==ADMIN_PASS:
                    st.session_state.is_admin=True
                    st.success("Acceso concedido ✅")
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas ❌")
    else:
        admin_tab = st.tabs(["📊 Dashboard","📄 Reportes"])

        # ---------------------------
        # DASHBOARD
        # ---------------------------
        with admin_tab[0]:

            st.subheader("Dashboard Semanal Comparativo")
            # --------------------
            # FILTROS
            # --------------------
            # Normalizar columna semana
            df_all["semana"] = (
                df_all["semana"]
                .astype(str)
                .str.strip()
            )
            df_all = df_all[df_all["semana"].str.lower() != "nan"]
            semanas = sorted(df_all["semana"].dropna().unique())
            
            tls = ["Todos"] + sorted(df_all["tl"].dropna().unique())
            projects = ["Todos"] + sorted(df_all["proyecto"].dropna().unique())

            col1, col2, col3 = st.columns(3)

            selected_week_dash = col1.selectbox(
                "Semana",
                semanas,
                key="dash_week"
            )

            selected_tl_dash = col2.selectbox(
                "TL",
                tls,
                key="dash_tl"
            )

            selected_project_dash = col3.selectbox(
                "Proyecto",
                projects,
                format_func=lambda x: x,
                key="dash_project"
            )

            # --------------------
            # FILTRADO INDEPENDIENTE
            # --------------------
            df_dash = df_all[df_all["semana"] == selected_week_dash].copy()

            if selected_tl_dash != "Todos":
                df_dash = df_dash[df_dash["tl"] == selected_tl_dash]

            if selected_project_dash != "Todos":
                df_dash = df_dash[df_dash["proyecto"] == selected_project_dash]

            if df_dash.empty:
                st.warning("No hay datos para los filtros seleccionados")
                st.stop()

            hours_by_tl = df_dash.groupby("tl", as_index=False).agg(Horas_totales=("realtime","sum"))
            fig_hours = px.bar(hours_by_tl, x="tl", y="Horas_totales", text_auto=".2f",
                               labels={"tl":"tl","Horas_totales":"Horas"},
                               title=f"Horas totales por TL — {selected_week_dash}")
            fig_hours.update_layout(plot_bgcolor="white", paper_bgcolor="white", title_font=dict(size=18))
            st.plotly_chart(fig_hours,use_container_width=True)

            status_by_tl = df_dash.groupby(["tl","status"], as_index=False).size().rename(columns={"size":"Cantidad"})
            status_colors = {"Exitosa":"#2ECC71","Parcial":"#F1C40F","Fallida":"#E74C3C"}
            fig_status = px.bar(status_by_tl, x="tl", y="Cantidad", color="status", text_auto=True,
                                color_discrete_map=status_colors, title="Estado de actividades por TL")
            fig_status.update_layout(barmode="stack", plot_bgcolor="white", paper_bgcolor="white", title_font=dict(size=18))
            st.plotly_chart(fig_status,use_container_width=True)

            ranking = hours_by_tl.sort_values("Horas_totales", ascending=False).reset_index(drop=True)
            ranking.index += 1
            st.markdown("### 🏆 Ranking de TL por horas trabajadas")
            st.dataframe(ranking,use_container_width=True)

        # ---------------------------
        # REPORTES
        # ---------------------------
        with admin_tab[1]:
            st.subheader("Reporte de Actividades")
            df_all["timestamp"] = pd.to_datetime(df_all["timestamp"], errors="coerce", utc=True)
            if df_all.empty:
                st.info("Aún no hay actividades registradas.")
            else:
                tls = ["Todos"] + sorted(df_all["tl"].dropna().unique())
                semanas = sorted(df_all["semana"].unique())
                colf1,colf2 = st.columns(2)

                projects = ["Todos"] + sorted(df_all["proyecto"].dropna().unique())

                colf1, colf2, colf3 = st.columns(3)
                selected_tl = colf1.selectbox(
                    "Filtrar por TL",
                    tls,
                    key="filter_tl_admin"
                )
                selected_week = colf2.selectbox("Seleccionar Semana", semanas)
                selected_project = colf3.selectbox(
                    "Proyecto",
                    projects,
                    format_func=lambda x: x,
                    key="admin_project_filter"
                )

                # DataFrame base por semana (obligatoria)
                df_filtered = df_all[df_all["semana"] == selected_week].copy()

                # Filtro TL (opcional)
                if selected_tl != "Todos":
                    df_filtered = df_filtered[df_filtered["tl"] == selected_tl]

                # Filtro Proyecto (opcional)
                if selected_project != "Todos":
                    df_filtered = df_filtered[df_filtered["proyecto"] == selected_project]

                if df_filtered.empty:
                    st.warning("No hay datos para los filtros seleccionados")
                    st.stop()

                pie_calc = df_filtered.groupby("actividad",as_index=False).agg(RealTime_sum=("realtime","sum"))
                total = pie_calc["RealTime_sum"].sum()
                pie_calc["Porcentaje"] = pie_calc["RealTime_sum"]/total*100
                fig = px.pie(pie_calc, names="actividad", values="RealTime_sum", hole=0.35)
                st.plotly_chart(fig,use_container_width=True)

                with st.expander("Ver registros cargados"):
                    st.dataframe(df_filtered.sort_values("timestamp",ascending=False).assign(
                        Fecha=lambda x: x["timestamp"].dt.tz_convert(LOCAL_TZ).dt.date,
                        Hora=lambda x: x["timestamp"].dt.tz_convert(LOCAL_TZ).dt.strftime("%H:%M:%S")
                    )[["tl","semana","proyecto","actividad","status","realtime","Fecha","Hora"]], use_container_width=True)

                HORA_LIMITE=18
                # Asegurar tipo datetime
                df_filtered["timestamp"] = pd.to_datetime(df_filtered["timestamp"], errors="coerce", utc=True)

                # Eliminar fechas inválidas
                df_filtered = df_filtered.dropna(subset=["timestamp"])

                if df_filtered.empty:
                    st.warning("No hay datos con fechas válidas para mostrar")
                    st.stop()

                # Fechas mín y máx (date, no datetime)
                min_date = df_filtered["timestamp"].min().date()
                max_date = df_filtered["timestamp"].max().date()

                date_range = st.date_input(
                    "Rango de fechas",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="admin_date_range"
                )

                if len(date_range) == 2:
                    df_filtered = df_filtered[
                    (df_filtered["timestamp"].dt.date >= date_range[0]) &
                    (df_filtered["timestamp"].dt.date <= date_range[1])
                ]

                df_filtered["timestamp_local"] = df_filtered["timestamp"].dt.tz_convert(LOCAL_TZ)
                df_filtered["Cumplimiento"] = df_filtered["timestamp_local"].dt.hour.apply(lambda h: "🟢 A tiempo" if h<HORA_LIMITE else "🔴 Fuera de horario")
                on_time = (df_filtered["timestamp_local"].dt.hour < HORA_LIMITE).sum()
                late = (df_filtered["timestamp_local"].dt.hour >= HORA_LIMITE).sum()
                total = len(df_filtered)
                col1,col2,col3 = st.columns(3)
                col1.metric("🟢 A tiempo",on_time)
                col2.metric("🔴 Fuera de horario",late)
                col3.metric("📊 Total registros",total)

                df_filtered["Cumplimiento"] = df_filtered["status"].map({
                    "Exitosa": "🟢 A tiempo",
                    "Parcial": "🟡 Parcial",
                    "Fallida": "🔴 Fallida"
                })

                df_status = df_filtered.groupby(["actividad","status"]).size().reset_index(name="Cantidad")
                fig_status = px.bar(df_status,x="actividad",y="Cantidad",color="status",barmode="group",
                                    text_auto=True,color_discrete_map=status_colors)
                st.plotly_chart(fig_status,use_container_width=True)

                status_summary = df_filtered["status"].value_counts(normalize=True).mul(100).reset_index()
                status_summary.columns=["status","Porcentaje"]
                fig_prog = px.bar(status_summary,x="Porcentaje",y="status",orientation="h",color="status",
                                  text=status_summary["Porcentaje"].round(1).astype(str)+"%", color_discrete_map=status_colors)
                fig_prog.update_layout(xaxis=dict(range=[0,100],title="Porcentaje"),yaxis_title="",showlegend=False,height=220)
                fig_prog.update_traces(textposition="inside")
                st.plotly_chart(fig_prog,use_container_width=True)

        if st.button("🔓 Cerrar sesión Admin"):
            st.session_state.is_admin=False
            st.rerun()
