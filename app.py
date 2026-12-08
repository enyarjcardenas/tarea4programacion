# //////////////////////////////////////////////////////
#
# Autor: Enyar Jamilton Cardenas Chavarria
# Especialización en Ciencias y Análisis de Datos
#
# //////////////////////////////////////////////////////



import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# *********************************************
# Configuración general
# *********************************************
st.set_page_config(
    page_title="Terremotos 1965-2016",
    page_icon="🌍",
    layout="wide",
)
sns.set_theme(style="whitegrid")

CATEGORIAS = ["moderate", "strong", "major", "great"]
ETIQUETAS_NIVEL = {
    "moderate": "Moderado (5,5 a 5,9)",
    "strong": "Fuerte (6,0 a 6,9)",
    "major": "Mayor (7,0 a 7,9)",
    "great": "Gran terremoto (8,0 o más)",
}
COLORES_NIVEL = {
    ETIQUETAS_NIVEL["moderate"]: "#4c72b0",
    ETIQUETAS_NIVEL["strong"]: "#f2a900",
    ETIQUETAS_NIVEL["major"]: "#c0392b",
    ETIQUETAS_NIVEL["great"]: "#2e8b57",
}
FIGSIZE = (6, 4.2)
ALPHA = 0.05


# *********************************************
# Utilidades
# *********************************************
def fmt(x, dec=0):
    """Formato numérico en español: 23.232 y 71,31."""
    if x is None:
        return "—"
    try:
        if np.isnan(x):
            return "—"
    except TypeError:
        return str(x)
    s = f"{x:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def titulo(ax, texto, size=12):
    ax.set_title(textwrap.fill(texto, 50), fontsize=size, fontweight="bold")


def mostrar(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


@st.cache_data
def cargar_datos():
    df = pd.read_csv("database.csv")
    
    fechas = pd.to_datetime(df["Date"], format="%m/%d/%Y", errors="coerce")
    faltan = fechas.isna()
    if faltan.any():
        alterna = pd.to_datetime(df.loc[faltan, "Date"], errors="coerce", utc=True)
        alterna = alterna.dt.tz_localize(None)
        fechas = fechas.fillna(alterna)
    df["Date"] = fechas
    df = df.dropna(subset=["Date"]).copy()
    df["Año"] = df["Date"].dt.year.astype(int)

    # Nivel de magnitud (misma categorización del análisis original)
    rangos = [5.5, 6.0, 7.0, 8.0, float("inf")]
    df["Cat_magnitude"] = pd.cut(
        df["Magnitude"],
        bins=rangos,
        labels=CATEGORIAS,
        right=False,
        include_lowest=True,
    )
    return df


@st.cache_data
def aplicar_filtros(df, tipos, niveles, rango_mag, rango_prof, rango_anio):
    """Aplica los filtros seleccionados y almacena en caché el resultado."""
    mask = (
        df["Type"].isin(tipos)
        & df["Cat_magnitude"].isin(niveles)
        & df["Magnitude"].between(rango_mag[0], rango_mag[1])
        & df["Depth"].between(rango_prof[0], rango_prof[1])
        & df["Año"].between(rango_anio[0], rango_anio[1])
    )
    return df.loc[mask].copy()


@st.cache_data
def calcular_resumen_completo(df):
    """Calcula y almacena en caché los indicadores del conjunto completo."""
    total = len(df)
    anio_inicio = int(df["Año"].min())
    anio_fin = int(df["Año"].max())

    sismos = df[df["Type"] == "Earthquake"]
    n_sismos = len(sismos)
    pct_sismos = n_sismos / total * 100
    n_explosiones = int((df["Type"] == "Nuclear Explosion").sum())
    n_otros = total - n_sismos - n_explosiones

    niveles = (
        df["Cat_magnitude"].value_counts()
        .reindex(CATEGORIAS)
        .fillna(0)
    )
    pct_moderados = niveles["moderate"] / niveles.sum() * 100
    n_grandes = int(niveles["great"])

    profundidades = sismos["Depth"]
    pct_superficiales = (profundidades < 70).mean() * 100
    pct_intermedios = (
        ((profundidades >= 70) & (profundidades < 300)).mean() * 100
    )
    pct_profundos = (profundidades >= 300).mean() * 100
    mediana_profundidad = profundidades.median()

    media_explosiones = df.loc[
        df["Type"] == "Nuclear Explosion", "Depth"
    ].mean()

    anual = sismos.groupby("Año").size()
    promedio_inicio = anual[anual.index <= anio_inicio + 4].mean()
    promedio_final = anual[anual.index >= anio_fin - 4].mean()
    anio_pico = int(anual.idxmax())
    cantidad_pico = int(anual.max())

    pct_revisados = (df["Status"] == "Reviewed").mean() * 100
    magnitud_maxima = df["Magnitude"].max()

    return {
        "N": total,
        "a0": anio_inicio,
        "a1": anio_fin,
        "sism": sismos,
        "n_eq": n_sismos,
        "pct_eq": pct_sismos,
        "n_nuc": n_explosiones,
        "n_otros": n_otros,
        "niv": niveles,
        "pct_mod": pct_moderados,
        "n_great": n_grandes,
        "prof": profundidades,
        "pct_sup": pct_superficiales,
        "pct_int": pct_intermedios,
        "pct_pro": pct_profundos,
        "mediana_prof": mediana_profundidad,
        "media_nuc": media_explosiones,
        "anual": anual,
        "ini": promedio_inicio,
        "fin": promedio_final,
        "pico_anio": anio_pico,
        "pico_n": cantidad_pico,
        "pct_rev": pct_revisados,
        "mag_max_global": magnitud_maxima,
    }





# *********************************************
# Carga de datos
# *********************************************
try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró el archivo **database.csv**. Colócalo en la misma carpeta que app.py.")
    st.stop()




# *********************************************
# Encabezado
# *********************************************
st.title("🌍 Análisis exploratorio e identificación de patrones temporales y geográficos de terremotos (1965 y 2016)")
st.subheader('Dataset "Significant Earthquakes 1965–2016", recopilados por Servicio Geológico de Estados Unidos')




# *********************************************
# Sidebar: filtros
# *********************************************
st.sidebar.header("⚙️ Filtros del análisis")

tipos = sorted(df["Type"].dropna().unique().tolist())
mag_min = float(np.floor(df["Magnitude"].min() * 10) / 10)
mag_max = float(np.ceil(df["Magnitude"].max() * 10) / 10)
prof_min = float(np.floor(df["Depth"].min()))
prof_max = float(np.ceil(df["Depth"].max()))
anio_min, anio_max = int(df["Año"].min()), int(df["Año"].max())


def restablecer_filtros():
    """Restaura los valores iniciales de todos los filtros."""
    st.session_state["filtro_tipo"] = tipos
    st.session_state["filtro_nivel"] = CATEGORIAS
    st.session_state["filtro_magnitud"] = (mag_min, mag_max)
    st.session_state["filtro_profundidad"] = (prof_min, prof_max)
    st.session_state["filtro_anio"] = (anio_min, anio_max)


sel_tipo = st.sidebar.multiselect(
    "Tipo de evento",
    tipos,
    default=tipos,
    key="filtro_tipo",
    help="Terremoto natural, explosión nuclear, otras explosiones, etc.",
)
sel_nivel = st.sidebar.multiselect(
    "Nivel de magnitud",
    CATEGORIAS,
    default=CATEGORIAS,
    key="filtro_nivel",
    format_func=lambda c: ETIQUETAS_NIVEL[c],
    help="Clasificación de qué tan fuerte fue el evento.",
)
sel_mag = st.sidebar.slider(
    "Magnitud (fuerza del evento)",
    mag_min,
    mag_max,
    (mag_min, mag_max),
    step=0.1,
    key="filtro_magnitud",
)
sel_prof = st.sidebar.slider(
    "Profundidad (km bajo la superficie)",
    prof_min,
    prof_max,
    (prof_min, prof_max),
    step=1.0,
    key="filtro_profundidad",
)
sel_anio = st.sidebar.slider(
    "Año",
    anio_min,
    anio_max,
    (anio_min, anio_max),
    step=1,
    key="filtro_anio",
)

st.sidebar.button(
    "Restablecer filtros",
    on_click=restablecer_filtros,
    use_container_width=True,
)

dff = aplicar_filtros(
    df,
    tuple(sel_tipo),
    tuple(sel_nivel),
    tuple(sel_mag),
    tuple(sel_prof),
    tuple(sel_anio),
)

st.sidebar.markdown("---")
st.sidebar.metric("Registros seleccionados", f"{fmt(len(dff))} de {fmt(len(df))}")





# *********************************************
# Pestañas
# *********************************************
tab1, tab2, tab3, tab4 = st.tabs(
    ["Exploración de datos", "Visualizaciones", "Validación estadística", "Acerca del análisis"]
)





# *********************************************
# SECCIÓN 1: Exploración de datos
# *********************************************
with tab1:
    st.header("Exploración de datos")
    st.caption("Esta pestaña responde a los filtros activos de la barra lateral.")

    if dff.empty:
        st.warning("Con los filtros actuales no hay registros. Amplía los filtros de la barra lateral.")
    else:
        st.markdown("Resumen de los registros que cumplen los filtros activos:")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Registros", fmt(len(dff)), help="Cantidad de eventos que cumplen los filtros.")
        c2.metric("Magnitud media", fmt(dff["Magnitude"].mean(), 2),
                  help="Fuerza promedio de los eventos.")
        c3.metric("Desv. estándar magnitud", fmt(dff["Magnitude"].std(), 2),
                  help="Qué tanto se alejan, en general, las magnitudes del promedio.")
        c4.metric("Profundidad media (km)", fmt(dff["Depth"].mean(), 1),
                  help="Profundidad promedio bajo la superficie.")
        c5.metric("Desv. estándar profundidad (km)", fmt(dff["Depth"].std(), 1),
                  help="Qué tanto se alejan, en general, las profundidades del promedio.")

        st.markdown("#### Tabla de registros")
        todas = st.checkbox("Mostrar todas las columnas", value=False)
        columnas_base = ["Date", "Año", "Type", "Magnitude", "Cat_magnitude",
                         "Magnitude Type", "Depth", "Latitude", "Longitude", "Status"]
        tabla = dff if todas else dff[columnas_base]
        tabla = tabla.copy()
        configuracion_columnas = {
            "Date": st.column_config.DateColumn(
                "Fecha del evento",
                format="DD/MM/YYYY",
            ),
            "Año": st.column_config.NumberColumn("Año", format="%d"),
            "Magnitude": st.column_config.NumberColumn("Magnitud", format="%.1f"),
            "Depth": st.column_config.NumberColumn("Profundidad (km)", format="%.1f"),
            "Latitude": st.column_config.NumberColumn("Latitud", format="%.4f"),
            "Longitude": st.column_config.NumberColumn("Longitud", format="%.4f"),
            "Cat_magnitude": st.column_config.TextColumn("Nivel de magnitud"),
            "Magnitude Type": st.column_config.TextColumn("Tipo de magnitud"),
            "Type": st.column_config.TextColumn("Tipo de evento"),
            "Status": st.column_config.TextColumn("Estado del registro"),
        }
        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True,
            column_config=configuracion_columnas,
        )
        st.download_button(
            "Descargar registros filtrados (CSV)",
            data=tabla.to_csv(index=False).encode("utf-8"),
            file_name="terremotos_filtrados.csv",
            mime="text/csv",
        )






# *********************************************
# SECCIÓN 2: Visualizaciones
# *********************************************
with tab2:
    st.header("Visualizaciones")
    st.caption("Estas visualizaciones se actualizan según los filtros activos de la barra lateral.")

    st.markdown("#### Filtros activos")
    resumen_tipos = ", ".join(sel_tipo) if sel_tipo else "Ninguno"
    resumen_niveles = (
        ", ".join(ETIQUETAS_NIVEL[nivel] for nivel in sel_nivel)
        if sel_nivel else "Ninguno"
    )
    st.markdown(
        f"- **Tipo de evento:** {resumen_tipos}  \\n"
        f"- **Nivel de magnitud:** {resumen_niveles}  \\n"
        f"- **Magnitud:** {fmt(sel_mag[0], 1)} a {fmt(sel_mag[1], 1)}  \\n"
        f"- **Profundidad:** {fmt(sel_prof[0], 0)} a {fmt(sel_prof[1], 0)} km  \\n"
        f"- **Periodo:** {sel_anio[0]} a {sel_anio[1]}  \\n"
        f"- **Registros resultantes:** {fmt(len(dff))} de {fmt(len(df))}"
    )
    st.markdown("---")

    if dff.empty:
        st.warning("Con los filtros actuales no hay registros para graficar.")
    else:
        fila1 = st.columns(2)
        fila2 = st.columns(2)

        # ---- Gráfico 1: frecuencia de tipo de magnitud
        with fila1[0]:
            frecuencias = dff["Magnitude Type"].value_counts()
            if frecuencias.empty:
                st.info("No hay datos de tipo de magnitud con los filtros actuales.")
            else:
                fig, ax = plt.subplots(figsize=FIGSIZE)
                sns.countplot(data=dff, y="Magnitude Type", order=frecuencias.index,
                              color="steelblue", ax=ax)
                ax.bar_label(ax.containers[0], labels=[fmt(v) for v in frecuencias.values], padding=4)
                ax.margins(x=0.18)  # deja espacio para las etiquetas
                titulo(ax, "Frecuencia de tipo de Magnitud de sismos")
                ax.set_xlabel("N° de registros")
                ax.set_ylabel("Tipo Magnitud")
                mostrar(fig)
            st.caption("Muestra cuántos eventos se midieron con cada método de cálculo de la fuerza del sismo.")

        # ---- Gráfico 2: proporción por estado
        with fila1[1]:
            conteo_status = dff["Status"].value_counts()
            if conteo_status.empty:
                st.info("No hay datos de estado con los filtros actuales.")
            else:
                colores = sns.color_palette("pastel", len(conteo_status))
                total = conteo_status.sum()
                fig, ax = plt.subplots(figsize=FIGSIZE)
                ax.pie(
                    conteo_status.values,
                    labels=conteo_status.index,
                    colors=colores,
                    autopct=lambda p: f"{fmt(p, 1)}%\n({fmt(p * total / 100)})",
                    startangle=90,
                    counterclock=False,
                )
                titulo(ax, "Proporción de registros por estado (Status)")
                mostrar(fig)
            st.caption("Indica qué parte de los registros ya fue revisada por especialistas y cuál es automática.")

        # ---- Gráfico 3: tendencia anual
        with fila2[0]:
            sismos = dff[dff["Type"] == "Earthquake"]
            if sismos.empty:
                st.info("No hay terremotos (Earthquake) con los filtros actuales.")
            else:
                conteo_anual = sismos.groupby("Año").size().reset_index(name="N° de sismos")
                fig, ax = plt.subplots(figsize=FIGSIZE)
                sns.lineplot(data=conteo_anual, x="Año", y="N° de sismos",
                             marker="o", color="darkgreen", ax=ax)
                titulo(ax, f"Tendencia de sismos por año ({sel_anio[0]}-{sel_anio[1]})")
                ax.set_xlabel("Año")
                ax.set_ylabel("N° de sismos")
                mostrar(fig)
            st.caption("Muestra cuántos terremotos se registraron cada año.")

        # ---- Gráfico 4: dispersión entre estaciones sísmicas
        with fila2[1]:
            v1_s = "Depth Seismic Stations"
            v2_s = "Magnitude Seismic Stations"
            datos_disp = dff[[v1_s, v2_s]].dropna()
            if datos_disp.empty:
                st.info("No hay datos de estaciones sísmicas con los filtros actuales.")
            else:
                fig, ax = plt.subplots(figsize=FIGSIZE)
                sns.scatterplot(data=datos_disp, x=v1_s, y=v2_s, alpha=0.7,
                                color="darkblue", s=20, ax=ax)
                titulo(ax, f"Relación ente {v1_s} vs {v2_s}")
                mostrar(fig)
            st.caption("Cada punto es un evento: compara cuántas estaciones midieron su profundidad y su fuerza.")





# *********************************************
# SECCIÓN 3: Validación estadística
# *********************************************
with tab3:
    st.header("Validación estadística")
    st.caption("Esta pestaña responde a los filtros activos de la barra lateral.")
    st.markdown(
        "**Pregunta:** ¿los terremotos y las explosiones nucleares ocurren, en promedio, "
        "a la misma profundidad? La respuesta se recalcula con los filtros activos."
    )

    with st.expander("Hipótesis planteadas", expanded=False):
        st.markdown(
            "Sea u1 la profundidad media de los eventos tipo *Earthquake* y u2 la de los eventos "
            "tipo *Nuclear Explosion*.\n\n"
            "- **H0: u1 = u2.** No hay diferencia significativa entre la profundidad media de los "
            "sismos y la de las explosiones nucleares.\n"
            "- **H1: u1 ≠ u2.** Sí hay diferencia significativa entre ambas profundidades medias."
        )

    grupos = dff[dff["Type"].isin(["Earthquake", "Nuclear Explosion"])]
    depth_equake = dff.loc[dff["Type"] == "Earthquake", "Depth"].dropna()
    depth_nexplosion = dff.loc[dff["Type"] == "Nuclear Explosion", "Depth"].dropna()

    if len(depth_equake) < 2 or len(depth_nexplosion) < 2:
        st.info(
            "Para hacer la comparación se necesitan al menos 2 registros de terremotos y 2 de "
            "explosiones nucleares. Ajusta los filtros (por ejemplo, incluye ambos tipos de evento "
            "y amplía los rangos)."
        )
        if not grupos.empty:
            st.write(f"Registros disponibles ahora: terremotos = {fmt(len(depth_equake))}, "
                     f"explosiones nucleares = {fmt(len(depth_nexplosion))}.")
    else:
        resumen = (
            grupos.groupby("Type")["Depth"]
            .agg(["count", "mean", "median", "std"]).round(2)
            .rename(columns={"count": "Registros", "mean": "Media (km)",
                             "median": "Mediana (km)", "std": "Desv. estándar (km)"})
        )
        st.markdown("#### Resumen por tipo de evento")
        st.dataframe(resumen)

        n1, n2 = len(depth_equake), len(depth_nexplosion)
        m1, m2 = depth_equake.mean(), depth_nexplosion.mean()
        md1, md2 = depth_equake.median(), depth_nexplosion.median()
        s1, s2 = depth_equake.std(), depth_nexplosion.std()
        diff = m1 - m2

        t_stat, p_value = stats.ttest_ind(depth_equake, depth_nexplosion, equal_var=False)

        if np.isnan(p_value):
            st.info("Con estos filtros los datos de ambos grupos son idénticos entre sí "
                    "y no es posible calcular la prueba. Amplía los filtros.")
        else:
            p_txt = "p < 0,001" if p_value < 0.001 else f"p = {fmt(p_value, 4)}"
            p_metric = "< 0,001" if p_value < 0.001 else fmt(p_value, 4)

            k1, k2, k3 = st.columns(3)
            k1.metric("Diferencia de profundidad media (km)", fmt(diff, 2),
                      help="Terremotos menos explosiones nucleares.")
            k2.metric("Estadístico t", fmt(t_stat, 2),
                      help="Mide qué tan grande es la diferencia frente a la variación normal de los datos.")
            k3.metric("p-value", p_metric,
                      help="Probabilidad de ver una diferencia así solo por casualidad.")

            # Gráfico comparativo sencillo
            nombres = {"Earthquake": "Terremotos", "Nuclear Explosion": "Explosiones nucleares"}
            datos_g = pd.DataFrame({
                "Tipo": [nombres["Earthquake"], nombres["Nuclear Explosion"]] * 2,
                "Medida": ["Promedio"] * 2 + ["Valor central (mediana)"] * 2,
                "Profundidad (km)": [m1, m2, md1, md2],
            })
            fig, ax = plt.subplots(figsize=(7, 3.6))
            sns.barplot(data=datos_g, x="Tipo", y="Profundidad (km)", hue="Medida",
                        palette=["steelblue", "#f2a900"], ax=ax)
            for cont in ax.containers:
                ax.bar_label(cont, labels=[fmt(v.get_height(), 1) for v in cont], padding=3)
            ax.margins(y=0.15)
            titulo(ax, "¿A qué profundidad ocurre cada tipo de evento?")
            ax.set_xlabel("")
            ax.set_ylabel("Profundidad (km)")
            ax.legend(title="")
            col_g, _ = st.columns([2, 1])
            with col_g:
                mostrar(fig)

            # Interpretación en lenguaje claro
            hay_dif = p_value < ALPHA
            st.markdown("#### ¿Qué dicen los datos?")
            if hay_dif:
                mas_menos = "más profundo" if diff > 0 else "menos profundo"
                st.success(
                    f"**Se encontró evidencia estadística de una diferencia.** "
                    f"Con los filtros actuales, los terremotos tienen una profundidad media de "
                    f"**{fmt(m1, 1)} km** y las explosiones nucleares de **{fmt(m2, 1)} km**. "
                    f"La diferencia observada es estadísticamente significativa "
                    f"({p_txt}), con un nivel de significancia de {fmt(ALPHA, 2)}."
                )
                st.markdown(
                    f"- La mitad de los terremotos ocurre a menos de **{fmt(md1, 1)} km**; la mitad de "
                    f"las explosiones nucleares, a menos de **{fmt(md2, 1)} km**.\n"
                    f"- Tiene sentido: las explosiones nucleares se realizan en la superficie o muy cerca "
                    f"de ella, mientras que los terremotos naturales se originan a profundidades muy "
                    f"variables dentro de la Tierra."
                )
            else:
                st.warning(
                    f"**No se puede afirmar que haya una diferencia real.** Con los filtros actuales, "
                    f"la profundidad promedio de los terremotos es de {fmt(m1, 1)} km y la de las "
                    f"explosiones nucleares es de {fmt(m2, 1)} km. La diferencia observada "
                    f"({fmt(abs(diff), 1)} km) podría deberse a la casualidad con los datos "
                    f"disponibles."
                )

            with st.expander("Ver detalle técnico (opcional)"):
                asim = ""
                if m1 > md1:
                    asim = (f" Dado que la profundidad de los sismos presenta una distribución asimétrica "
                            f"(media superior a la mediana), la diferencia de medianas "
                            f"({fmt(md1, 1)} km frente a {fmt(md2, 1)} km) "
                            f"{'respalda' if hay_dif else 'complementa'} el mismo resultado.")
                decision = ("se rechaza la hipótesis nula, dado que existe una diferencia estadísticamente "
                            "significativa entre ambas profundidades medias."
                            if hay_dif else
                            "no se rechaza la hipótesis nula, ya que no hay evidencia de una diferencia "
                            "estadísticamente significativa entre ambas profundidades medias.")
                st.markdown(
                    f"Se aplicó una prueba t de Welch para muestras independientes (alpha = 0,05) para "
                    f"comparar la profundidad de los eventos tipo Earthquake (n = {fmt(n1)}; "
                    f"media = {fmt(m1, 2)} km; mediana = {fmt(md1, 1)} km; desviación estándar = "
                    f"{fmt(s1, 2)} km) y Nuclear Explosion (n = {fmt(n2)}; media = {fmt(m2, 2)} km; "
                    f"mediana = {fmt(md2, 1)} km; desviación estándar = {fmt(s2, 2)} km). La diferencia "
                    f"de medias observada fue de {fmt(diff, 2)} km, con un estadístico t = "
                    f"{fmt(t_stat, 2)} y {p_txt}, por lo que {decision}{asim}"
                )






# *********************************************
# SECCIÓN 4: Acerca del análisis (usa todo el conjunto de datos)
# *********************************************
with tab4:
    st.header("Acerca del análisis")
    st.info("Esta pestaña utiliza el conjunto completo de datos y no cambia con los filtros de la barra lateral.")

    # ---- Cifras base (calculadas y almacenadas en caché para el dataset completo)
    resumen_completo = calcular_resumen_completo(df)
    N = resumen_completo["N"]
    a0 = resumen_completo["a0"]
    a1 = resumen_completo["a1"]
    sism = resumen_completo["sism"]
    n_eq = resumen_completo["n_eq"]
    pct_eq = resumen_completo["pct_eq"]
    n_nuc = resumen_completo["n_nuc"]
    n_otros = resumen_completo["n_otros"]
    niv = resumen_completo["niv"]
    pct_mod = resumen_completo["pct_mod"]
    n_great = resumen_completo["n_great"]
    prof = resumen_completo["prof"]
    pct_sup = resumen_completo["pct_sup"]
    pct_int = resumen_completo["pct_int"]
    pct_pro = resumen_completo["pct_pro"]
    mediana_prof = resumen_completo["mediana_prof"]
    media_nuc = resumen_completo["media_nuc"]
    anual = resumen_completo["anual"]
    ini = resumen_completo["ini"]
    fin = resumen_completo["fin"]
    pico_anio = resumen_completo["pico_anio"]
    pico_n = resumen_completo["pico_n"]
    pct_rev = resumen_completo["pct_rev"]
    mag_max_global = resumen_completo["mag_max_global"]

    # ---- ¿Qué analicé?
    st.subheader("¿Qué analicé?")
    st.markdown(
        f"Revisé el registro de los **terremotos más importantes del mundo entre {a0} y {a1}**, recopilado por el Servicio Geológico de Estados Unidos. Incluye **{fmt(N)} eventos** de magnitud 5,5 o más (la magnitud es una medida de qué tan fuerte fue el sismo). De cada uno sabemos **cuándo** ocurrió, **dónde** (su ubicación en el mapa), **qué tan fuerte** fue, **qué tan profundo** estaba bajo la superficie y si fue un terremoto natural u otro tipo de evento, como una explosión nuclear. Busqué patrones en el tiempo, en el territorio y en la fuerza y profundidad de los eventos."
    )
    m1_, m2_, m3_ = st.columns(3)
    m1_.metric("Eventos registrados", fmt(N))
    m2_.metric("Periodo cubierto", f"{a0} – {a1}")
    m3_.metric("Mayor magnitud registrada", fmt(mag_max_global, 1))

    # ---- ¿Qué encontré?
    st.subheader("¿Qué encontré?")
    pico_nota = " (el año del gran terremoto de Japón)" if pico_anio == 2011 else ""
    st.markdown(
        f"1. **Casi todos son terremotos naturales.** {fmt(pct_eq, 1)} % de los eventos ({fmt(n_eq)}) son terremotos; el resto son explosiones nucleares ({fmt(n_nuc)}) y otros eventos poco frecuentes ({fmt(n_otros)}).\n"
        f"2. **La mayoría son moderados.** {fmt(pct_mod, 1)} % tuvo una fuerza entre 5,5 y 5,9. Los terremotos de 8,0 o más son muy raros: **{fmt(n_great)}** en {a1 - a0 + 1} años.\n"
        f"3. **No ocurren en cualquier lugar.** Los puntos del mapa dibujan franjas bien definidas, sobre todo alrededor del océano Pacífico (el llamado *Cinturón de Fuego*). Los más fuertes se concentran en lugares como Chile, Japón y Alaska.\n"
        f"4. **La mayoría ocurre cerca de la superficie.** {fmt(pct_sup, 1)} % de los terremotos ocurre a menos de 70 km de profundidad; la mitad, a menos de {fmt(mediana_prof, 0)} km. Solo {fmt(pct_pro, 1)} % es muy profundo (300 km o más).\n"
        f"5. **Las explosiones nucleares están casi en la superficie.** En promedio ocurren a {fmt(media_nuc, 1)} km, frente a {fmt(prof.mean(), 1)} km de los terremotos.\n"
        f"6. **Cada año se registran más eventos.** Entre {a0} y {a0 + 4} hubo en promedio {fmt(ini, 0)} terremotos al año; entre {a1 - 4} y {a1}, {fmt(fin, 0)}. El máximo fue en {pico_anio} con {fmt(pico_n)}{pico_nota}.\n"
        f"7. **Relación importante.** Se encontró una relación fuerte (81%) entre el número de estaciones que midieron la profundidad de un sismo y el número que midieron su magnitud. Esto no significa que una cifra cause la otra, sino que la cobertura de estaciones es un factor común en cómo se documenta cada evento. Se sugiere usar este dato como indicador de confianza del registro y revisar con cautela los eventos que tienen pocas estaciones..\n"
    )

    st.markdown("#### Los hallazgos en imágenes")

    # --- Imagen 1: mapa
    tmp = df.sort_values("Magnitude").copy()
    tmp["Nivel"] = tmp["Cat_magnitude"].map(ETIQUETAS_NIVEL).astype(str)
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.scatterplot(
        data=tmp, x="Longitude", y="Latitude", hue="Nivel",
        hue_order=[ETIQUETAS_NIVEL[c] for c in CATEGORIAS],
        palette=COLORES_NIVEL, alpha=0.45, edgecolor="none", s=14, ax=ax,
    )
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    titulo(ax, "¿Dónde han ocurrido los terremotos? (cada punto es un evento)", size=13)
    ax.set_xlabel("De oeste a este")
    ax.set_ylabel("De sur a norte")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", title="Qué tan fuerte fue")
    mostrar(fig)
    st.caption("Los eventos se agrupan en franjas: los terremotos no se reparten al azar por el planeta.")

    col_a, col_b = st.columns(2)

    # --- Imagen 2: niveles de fuerza
    with col_a:
        fig, ax = plt.subplots(figsize=FIGSIZE)
        etiquetas = [ETIQUETAS_NIVEL[c] for c in CATEGORIAS][::-1]
        valores = niv[CATEGORIAS].values[::-1]
        colores_b = [COLORES_NIVEL[e] for e in etiquetas]
        ax.barh(etiquetas, valores, color=colores_b)
        ax.bar_label(
            ax.containers[0],
            labels=[f"{fmt(v)}  ({fmt(v / niv.sum() * 100, 1)} %)" for v in valores],
            padding=4,
        )
        ax.margins(x=0.3)
        titulo(ax, "¿Qué tan fuertes son los terremotos?")
        ax.set_xlabel("Cantidad de eventos")
        mostrar(fig)
        st.caption("Cuanto más fuerte, menos frecuente: los grandes terremotos son raros.")

    # --- Imagen 3: profundidad
    with col_b:
        cats_prof = ["Superficiales\n(menos de 70 km)", "Intermedios\n(70 a 299 km)", "Profundos\n(300 km o más)"]
        pct_vals = [pct_sup, pct_int, pct_pro]
        fig, ax = plt.subplots(figsize=FIGSIZE)
        ax.bar(cats_prof, pct_vals, color=["#2a6fdb", "#f2a900", "#c0392b"])
        ax.bar_label(ax.containers[0], labels=[f"{fmt(v, 1)} %" for v in pct_vals], padding=3)
        ax.margins(y=0.15)
        titulo(ax, "¿A qué profundidad ocurren los terremotos?")
        ax.set_ylabel("Porcentaje de terremotos")
        mostrar(fig)
        st.caption("La gran mayoría ocurre cerca de la superficie de la Tierra.")

    

    # ---- ¿Qué significa?
    st.subheader("¿Qué significa?")
    st.markdown(
        f"Los resultados muestran que la actividad registrada corresponde principalmente a terremotos, mientras que las explosiones nucleares representan una proporción mínima. Aunque la mayoría de los eventos presenta una magnitud moderada, también se registran episodios de gran intensidad que, pese a ser menos frecuentes, deben tenerse en cuenta en la planificación de medidas de prevención. Asimismo, la actividad sísmica no se distribuye de manera uniforme en el mundo, sino que se concentra principalmente en determinadas franjas geográficas, mientras que otras regiones presentan menor frecuencia de eventos. La mayoría de los sismos ocurre cerca de la superficie, lo que puede incrementar sus efectos sobre el terreno. Por otra parte, las explosiones nucleares se caracterizan por ocurrir a profundidades muy cercanas a la superficie, a diferencia de los terremotos, que pueden originarse a mayores profundidades. También es importante aclarar que un mayor número de registros no necesariamente significa que ocurran más terremotos, pues puede responder a mejoras en los instrumentos y en la capacidad de detección. Finalmente, los datos permiten conocer las características y ubicación de los eventos, pero no reflejan directamente los daños ocasionados a las personas, las edificaciones o la infraestructura."
    )

    # ---- ¿Qué se recomendaría?
    st.subheader("¿Qué se recomendaría?")
    st.markdown(
        f"Concentrar los esfuerzos de prevención en las zonas donde se registra mayor actividad sísmica, especialmente en el borde del Pacífico, mediante planes de emergencia, simulacros y revisión de edificaciones e infraestructura crítica. Estas medidas deben considerar principalmente los sismos superficiales, que representan más del 80 % de los eventos, sin dejar de contemplar terremotos de gran magnitud, aunque sean poco frecuentes.\n"
        f"Asimismo, es importante diferenciar los terremotos de las explosiones nucleares, evitar interpretar el aumento de registros como un incremento del riesgo y complementar la información con datos de población y condiciones de las construcciones para orientar mejor las inversiones. Finalmente, se recomienda dar prioridad a los registros revisados por especialistas (88,7 %) y actualizar el análisis con información posterior a 2016.\n"
    )
