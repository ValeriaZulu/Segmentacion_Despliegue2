import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import io

# 1. Configuración de la página
st.set_page_config(
    page_title="Andes Retail - Dashboard Ejecutivo de Clientes",
    page_icon="📊",
    layout="wide"
)

# 2. Carga y generación de datos desnormalizados de ejemplo para simular la base corporativa
@st.cache_data
def cargar_datos_completos():
    np.random.seed(42)
    n_samples = 1200
    paises = ['Argentina', 'Chile', 'Colombia', 'México', 'Perú']
    categorias = ['Hogar y Decoración', 'Moda y Accesorios', 'Salud y Belleza', 'Tecnología']
    canales = ['App Móvil', 'Social Commerce', 'Web Desktop']

    data = pd.DataFrame({
        'CustomerID': [f"CUST-{1000+i}" for i in range(n_samples)],
        'Pais': np.random.choice(paises, n_samples, p=[0.1, 0.25, 0.3, 0.25, 0.1]),
        'Categoria_Favorita': np.random.choice(categorias, n_samples),
        'Canal_Principal': np.random.choice(canales, n_samples),
        'Antiguedad_Meses': np.random.randint(1, 48, n_samples),
        'Recencia_Dias': np.random.randint(1, 365, n_samples),
        'Frecuencia_Compras': np.random.randint(1, 30, n_samples),
        'Gasto_Total_USD': np.random.uniform(50, 6000, n_samples).round(2),
        'Articulos_Por_Orden': np.random.uniform(1.0, 7.0, n_samples).round(1),
        'Descuento_Promedio_Pct': np.random.uniform(2.0, 35.0, n_samples).round(1),
        'Puntaje_Satisfaccion': np.random.uniform(1.0, 5.0, n_samples).round(1),
        'Cluster': np.random.choice([0, 1, 2, 3], n_samples, p=[0.28, 0.18, 0.25, 0.29])
    })
    return data

df_raw = cargar_datos_completos()

# 3. Estructura de Perfiles de Clústeres (Estrategia Comercial)
perfiles_negocio = {
    0: {
        "Nombre": "Clúster 0: Mexicanos Consolidados (Moda)",
        "Descripción": "Clientes estables de México enfocados en moda y web desktop.",
        "Estrategia": "Programa de acumulación de puntos y preventas exclusivas de moda."
    },
    1: {
        "Nombre": "Clúster 1: Digitales en Desarrollo (Social/Sensibles)",
        "Descripción": "Nuevos usuarios que compran vía Social Commerce y responden a ofertas.",
        "Estrategia": "Cupones de segunda compra y descuentos por redes sociales."
    },
    2: {
        "Nombre": "Clúster 2: VIP de Alto Valor (Colombia)",
        "Descripción": "Nuestros clientes más rentables enfocados en compras de tecnología.",
        "Estrategia": "Atención personalizada, club VIP y lanzamientos prioritarios."
    },
    3: {
        "Nombre": "Clúster 3: Recurrentes de Hogar (Chile/Volumen)",
        "Descripción": "Clientes masivos chilenos enfocados en equipamiento para el hogar.",
        "Estrategia": "Venta cruzada y promociones por volumen en decoración de interiores."
    }
}

# 4. BARRA LATERAL - Filtros Globales
st.sidebar.title("⚙️ Filtros Globales")
st.sidebar.write("Usa los filtros de abajo para segmentar la base de clientes en tiempo real.")

# Filtros Multiselect
clusters_selected = st.sidebar.multiselect(
    "Segmento / Clúster asignado",
    options=sorted(df_raw['Cluster'].unique()),
    default=sorted(df_raw['Cluster'].unique()),
    format_func=lambda x: f"Clúster {x}"
)

pais_selected = st.sidebar.multiselect(
    "País de Residencia",
    options=sorted(df_raw['Pais'].unique()),
    default=sorted(df_raw['Pais'].unique())
)

cat_selected = st.sidebar.multiselect(
    "Categoría Favorita de Compra",
    options=sorted(df_raw['Categoria_Favorita'].unique()),
    default=sorted(df_raw['Categoria_Favorita'].unique())
)

canal_selected = st.sidebar.multiselect(
    "Canal Principal Utilizado",
    options=sorted(df_raw['Canal_Principal'].unique()),
    default=sorted(df_raw['Canal_Principal'].unique())
)

# Filtros Sliders de Rango
min_gasto, max_gasto = float(df_raw['Gasto_Total_USD'].min()), float(df_raw['Gasto_Total_USD'].max())
gasto_range = st.sidebar.slider(
    "Rango Gasto Total (USD)",
    min_value=min_gasto,
    max_value=max_gasto,
    value=(min_gasto, max_gasto),
    step=100.0
)

min_recencia, max_recencia = int(df_raw['Recencia_Dias'].min()), int(df_raw['Recencia_Dias'].max())
recencia_range = st.sidebar.slider(
    "Rango de Recencia (Días sin comprar)",
    min_value=min_recencia,
    max_value=max_recencia,
    value=(min_recencia, max_recencia)
)

# Aplicación de los Filtros a la Base de Datos
df_filtrado = df_raw[
    (df_raw['Cluster'].isin(clusters_selected)) &
    (df_raw['Pais'].isin(pais_selected)) &
    (df_raw['Categoria_Favorita'].isin(cat_selected)) &
    (df_raw['Canal_Principal'].isin(canal_selected)) &
    (df_raw['Gasto_Total_USD'].between(gasto_range[0], gasto_range[1])) &
    (df_raw['Recencia_Dias'].between(recencia_range[0], recencia_range[1]))
]

# Botón de Descarga en CSV
st.sidebar.markdown("---")
st.sidebar.subheader("📥 Exportación")
@st.cache_data
def convertir_a_csv(df):
    return df.to_csv(index=False).encode('utf-8')

csv_data = convertir_a_csv(df_filtrado)
st.sidebar.download_button(
    label="💾 Descargar Base Filtrada (CSV)",
    data=csv_data,
    file_name="base_clientes_filtrada.csv",
    mime="text/csv",
    use_container_width=True
)

# 5. CONTENIDO PRINCIPAL - Estructura de Tablero
st.title("📈 Tablero de Monitoreo de Segmentos y Clientes")
st.write("Analiza de manera agregada los KPI y comportamiento estratégico de los grupos de valor seleccionados.")

tab1, tab2 = st.tabs(["📊 Resumen Ejecutivo y KPIs", "📋 Detalle de Base Filtrada"])

# ========================================== PESTAÑA 1: KPI Y RESUMEN ==========================================
with tab1:
    st.subheader("📌 Métricas Clave de Rendimiento (KPIs)")
    
    # Validar si el set filtrado contiene registros
    if len(df_filtrado) > 0:
        # Fila de st.metrics
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        
        kpi1.metric(
            label="Clientes Seleccionados",
            value=f"{len(df_filtrado):,}",
            help="Cantidad total de clientes que coinciden con los filtros actuales"
        )
        kpi2.metric(
            label="Gasto Promedio",
            value=f"${df_filtrado['Gasto_Total_USD'].mean():.2f} USD"
        )
        kpi3.metric(
            label="Recencia Media",
            value=f"{df_filtrado['Recencia_Dias'].mean():.1f} Días"
        )
        kpi4.metric(
            label="Satisfacción Promedio",
            value=f"{df_filtrado['Puntaje_Satisfaccion'].mean():.2f} / 5.0"
        )
        
        # Fila con Tabla Comparativa y Gráfico de Distribución
        st.markdown("---")
        col_tabla, col_grafico = st.columns([3, 2])
        
        with col_tabla:
            st.subheader("📋 Matriz Comercial de Clústeres")
            st.write("Propuestas y caracterización de los clústeres representados en la muestra actual:")
            
            # Construir tabla dinámica para visualizar
            resumen_data = []
            for c_id in sorted(df_filtrado['Cluster'].unique()):
                df_c = df_filtrado[df_filtrado['Cluster'] == c_id]
                resumen_data.append({
                    "Clúster": f"Clúster {c_id}",
                    "Clientes Representados": len(df_c),
                    "Gasto Prom. (USD)": f"${df_c['Gasto_Total_USD'].mean():.2f}",
                    "Descripción": perfiles_negocio[c_id]["Descripción"],
                    "Oferta / Estrategia Recomendada": perfiles_negocio[c_id]["Estrategia"]
                })
            
            if resumen_data:
                st.dataframe(pd.DataFrame(resumen_data), hide_index=True, use_container_width=True)
            else:
                st.info("Selecciona al menos un clúster activo en el menú lateral para ver la matriz.")
                
        with col_grafico:
            st.subheader("📊 Composición del Segmento")
            tipo_analisis = st.selectbox(
                "Ver distribución por:",
                ["País", "Categoría Favorita", "Canal Principal"]
            )
            
            mapeo_col = {
                "País": "Pais",
                "Categoría Favorita": "Categoria_Favorita",
                "Canal Principal": "Canal_Principal"
            }
            
            col_analizar = mapeo_col[tipo_analisis]
            df_comp = df_filtrado[col_analizar].value_counts().reset_index()
            df_comp.columns = [tipo_analisis, 'Cantidad']
            
            fig_pie = px.pie(
                df_comp, 
                names=tipo_analisis, 
                values='Cantidad', 
                title=f"Distribución de Clientes según {tipo_analisis}",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(height=350, margin=dict(t=30, b=10, l=10, r=10))
            st.plotly_chart(fig_pie, use_container_width=True)
            
    else:
        st.warning("⚠️ No hay clientes con la combinación de filtros seleccionada. Por favor ajusta los filtros de la barra lateral.")

# ========================================== PESTAÑA 2: DETALLE DE BASE ==========================================
with tab2:
    st.subheader("🔍 Vista Previa de Datos Filtrados")
    st.write(f"Mostrando {len(df_filtrado)} registros filtrados listos para descargar o auditar individualmente:")
    
    if len(df_filtrado) > 0:
        st.dataframe(
            df_filtrado.sort_values(by="Gasto_Total_USD", ascending=False),
            use_container_width=True
        )
    else:
        st.info("Ajusta los filtros globales en la barra de la izquierda para desplegar la base.")
