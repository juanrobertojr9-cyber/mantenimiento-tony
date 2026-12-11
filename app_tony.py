import sqlite3
from datetime import datetime
from io import BytesIO
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Mantenimiento Tony", layout="wide", page_icon="🛠️")

DB_FILE = "tony_streamlit_prueba.db"

USUARIOS = {
    "Jefe":    {"pass": "1234", "rol": "JEFE"},
    "Lilia":   {"pass": "1111", "rol": "TRABAJADOR"},
    "Kemuel":  {"pass": "2222", "rol": "TRABAJADOR"},
    "Rogelio": {"pass": "3333", "rol": "TRABAJADOR"},
    "Juan":    {"pass": "4444", "rol": "TRABAJADOR"},
    "Arturo":  {"pass": "5555", "rol": "TRABAJADOR"},
    "Josue":   {"pass": "6666", "rol": "TRABAJADOR"},
}

SUCURSALES = [
    "229 - ALMACEN EJEMPLO 229",
    "230 - ALMACEN EJEMPLO 230",
    "231 - SUCURSAL CENTRO",
    "232 - SUCURSAL NORTE",
]

REFERENCIAS = [
    "FUMIGACION", "RECARGA DE EXTINTORES", "PULIDO DE PISOS", "CORTINAS METALICAS",
    "LIMPIEZA DE TINACOS Y CISTERNAS", "TRANSFORMADOR", "IMPERMEABILIZACION",
    "TABLEROS ELECTRICOS", "PUERTAS AUTOMATICAS", "PLANTA DE EMERGENCIA",
    "ANUNCIOS LUMINOSOS", "COMPRESOR DE AIRE", "PINTURA", "AIRE ACONDICIONADO",
    "ELECTRICIDAD", "PLOMERIA", "OBRA CIVIL", "DIVERSOS"
]

OTROS_OPCIONES = ["", "NP (NO PRESUPUESTADO)", "CVO", "PVO", "INV"]


def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sucursal TEXT,
            detalle TEXT,
            referencia TEXT,
            otros TEXT,
            proveedor TEXT,
            fecha TEXT,
            vale TEXT,
            importe REAL,
            capturado_por TEXT,
            estatus TEXT
        )
    """)
    conn.commit()
    conn.close()


def cargar_gastos(sucursal=None):
    conn = sqlite3.connect(DB_FILE)
    if sucursal and sucursal != "TODAS LAS SUCURSALES":
        df = pd.read_sql_query("SELECT * FROM gastos WHERE sucursal = ? ORDER BY id ASC", conn, params=(sucursal,))
    else:
        df = pd.read_sql_query("SELECT * FROM gastos ORDER BY id ASC", conn)
    conn.close()
    return df


def exportar_excel_bytes(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Control_Gastos")
    return output.getvalue()


init_db()

if "usuario" not in st.session_state:
    st.session_state.usuario = None
    st.session_state.rol = None
    st.session_state.pagina = "PORTAL"


# ============================================================
#  1. PANTALLA DE INICIO DE SESIÓN
# ============================================================
if st.session_state.usuario is None:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        with st.container(border=True):
            st.subheader("🛠️ MANTENIMIENTO TONY")
            st.caption("Inicia sesión con tu usuario asignado")
            user = st.selectbox("Usuario", list(USUARIOS.keys()))
            pwd = st.text_input("Contraseña", type="password")
            if st.button("Ingresar al Sistema", type="primary", use_container_width=True):
                if USUARIOS[user]["pass"] == pwd:
                    st.session_state.usuario = user
                    st.session_state.rol = USUARIOS[user]["rol"]
                    st.session_state.pagina = "PORTAL"
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta.")
            st.info("Claves de prueba: **Jefe** = `1234` | **Lilia** = `1111` | **Kemuel** = `2222`")
    st.stop()


# ============================================================
#  BARRA SUPERIOR DE NAVEGACIÓN
# ============================================================
top_l, top_r = st.columns([4, 1.5])
with top_l:
    st.markdown(f"### 🛠️ Sistema de Control de Mantenimiento — **{st.session_state.usuario}** (`{st.session_state.rol}`)")
with top_r:
    c_nav1, c_nav2 = st.columns(2)
    with c_nav1:
        if st.button("🏠 Portal", use_container_width=True):
            st.session_state.pagina = "PORTAL"
            st.rerun()
    with c_nav2:
        if st.button("🚪 Salir", use_container_width=True):
            st.session_state.usuario = None
            st.session_state.rol = None
            st.rerun()

st.divider()


# ============================================================
#  2. PORTAL PRINCIPAL
# ============================================================
if st.session_state.pagina == "PORTAL":
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.subheader("1. Control de Gastos")
            st.write("Captura diaria por sucursal con bloqueo automático y autorización del Jefe.")
            if st.button("Abrir Control de Gastos", type="primary", use_container_width=True):
                st.session_state.pagina = "GASTOS"
                st.rerun()
    with c2:
        with st.container(border=True):
            st.subheader("2. Bitácoras")
            st.write("Vales autorizados y captura de facturas por cada trabajador.")
            if st.button("Abrir Bitácoras", use_container_width=True):
                st.info("Módulo 2 listo para conectar en el siguiente paso.")
    with c3:
        with st.container(border=True):
            st.subheader("3. Expediente Final")
            st.write("Consolidado general de mantenimiento y descarga en Excel.")
            if st.button("Abrir Expediente Final", use_container_width=True):
                st.info("Módulo 3 listo para conectar en el siguiente paso.")


# ============================================================
#  3. MÓDULO 1: CONTROL DE GASTOS
# ============================================================
elif st.session_state.pagina == "GASTOS":
    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        suc_sel = st.selectbox("Selecciona Sucursal:", ["TODAS LAS SUCURSALES"] + SUCURSALES, index=1)
    with f_col2:
        df_export = cargar_gastos(suc_sel)
        st.markdown("<br>", unsafe_allow_html=True)
        st.download_button(
            label="📥 Descargar Excel (.xlsx)",
            data=exportar_excel_bytes(df_export),
            file_name=f"Control_Gastos_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    df_actual = cargar_gastos(suc_sel)

    st.markdown("#### 📋 Registros Guardados (Bloqueados contra edición)")
    if df_actual.empty:
        st.caption("Aún no hay gastos registrados en esta sucursal.")
    else:
        acum = []
        total = 0.0
        for _, row in df_actual.iterrows():
            if row["estatus"] != "CANCELADO":
                total += float(row["importe"] or 0)
            acum.append(total)
        df_actual["acumulado"] = acum

        if st.session_state.rol == "JEFE":
            df_jefe = df_actual.copy()
            df_jefe.insert(0, "Seleccionar", False)
            editado_jefe = st.data_editor(
                df_jefe,
                hide_index=True,
                use_container_width=True,
                disabled=["id", "sucursal", "detalle", "referencia", "otros", "proveedor", "fecha", "vale", "importe", "acumulado", "capturado_por", "estatus"],
                key="tabla_jefe"
            )
            b1, b2, _ = st.columns([1.2, 1.2, 3])
            ids_sel = editado_jefe[editado_jefe["Seleccionar"]]["id"].tolist()
            with b1:
                if st.button("✅ Autorizar Seleccionados", type="primary", use_container_width=True):
                    if ids_sel:
                        conn = sqlite3.connect(DB_FILE)
                        conn.executemany("UPDATE gastos SET estatus = 'AUTORIZADO' WHERE id = ?", [(i,) for i in ids_sel])
                        conn.commit()
                        conn.close()
                        st.rerun()
            with b2:
                if st.button("❌ Cancelar Seleccionados", use_container_width=True):
                    if ids_sel:
                        conn = sqlite3.connect(DB_FILE)
                        conn.executemany("UPDATE gastos SET estatus = 'CANCELADO' WHERE id = ?", [(i,) for i in ids_sel])
                        conn.commit()
                        conn.close()
                        st.rerun()
        else:
            st.dataframe(df_actual, hide_index=True, use_container_width=True)

    st.markdown("#### ✍️ Capturar Nuevos Gastos (Agrega filas abajo como en Excel)")
    suc_default = SUCURSALES[0] if suc_sel == "TODAS LAS SUCURSALES" else suc_sel
    plantilla = pd.DataFrame([{
        "SUCURSAL": suc_default,
        "DETALLE DEL TRABAJO": "",
        "REFERENCIA": "ELECTRICIDAD",
        "OTROS": "",
        "PROVEEDOR": "",
        "VALE": "",
        "IMPORTE": 0.0
    }])

    nuevas_filas = st.data_editor(
        plantilla,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "SUCURSAL": st.column_config.SelectboxColumn("SUCURSAL", options=SUCURSALES, required=True),
            "DETALLE DEL TRABAJO": st.column_config.TextColumn("DETALLE DEL TRABAJO", width="large"),
            "REFERENCIA": st.column_config.SelectboxColumn("REFERENCIA", options=REFERENCIAS),
            "OTROS": st.column_config.SelectboxColumn("OTROS", options=OTROS_OPCIONES),
            "PROVEEDOR": st.column_config.TextColumn("PROVEEDOR"),
            "VALE": st.column_config.TextColumn("VALE"),
            "IMPORTE": st.column_config.NumberColumn("IMPORTE ($)", min_value=0.0, format="$%.2f"),
        },
        key="editor_nuevos"
    )

    if st.button("💾 Guardar y Bloquear Filas Capturadas", type="primary"):
        hoy = datetime.now().strftime("%d/%m/%Y")
        conn = sqlite3.connect(DB_FILE)
        guardados = 0
        for _, r in nuevas_filas.iterrows():
            det = str(r["DETALLE DEL TRABAJO"] or "").strip()
            imp = float(r["IMPORTE"] or 0)
            if det != "" and imp > 0:
                conn.execute("""
                    INSERT INTO gastos (sucursal, detalle, referencia, otros, proveedor, fecha, vale, importe, capturado_por, estatus)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (r["SUCURSAL"], det, r["REFERENCIA"], r["OTROS"], str(r["PROVEEDOR"] or ""), hoy, str(r["VALE"] or ""), imp, st.session_state.usuario, "PENDIENTE"))
                guardados += 1
        conn.commit()
        conn.close()
        if guardados > 0:
            st.success(f"Se guardaron {guardados} registro(s) nuevo(s).")
            st.rerun()
        else:
            st.warning("Escribe al menos el Detalle del Trabajo y un Importe mayor a 0.")
