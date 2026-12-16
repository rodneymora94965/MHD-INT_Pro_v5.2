# validacion_ui.py
# MHD-INT — Modo "Validación". Extraído de app_core_pro.py (división del monolito, ago-2026).
#
# CAMBIO dic-2026 (revisión tipo consultor): las condiciones iniciales son los valores de HOY,
# así que esta pantalla es una PRUEBA DE CONSISTENCIA. Cada fila muestra ahora el valor inicial
# (entrada) y su tipo: "Entrada" (el inicial ya es el real) o "Predicción" (el modelo llega solo).
# Ver la nota al principio de validacion.py.
#
# ETAPA 1 del i18n: todo texto visible sale de t() (locales/*/validacion.json).
import streamlit as st
import pandas as pd

from validacion import (validar_todos, resumen_tipos, VERIFICACION_VPLANET, validar_magnetopausa, FUENTE_MAGNETOPAUSA,
                        calibracion_tierra_luna, FUENTES_TIERRA_LUNA,
                        calibracion_escape, curva_escape, FUENTE_ESCAPE)
from i18n import t

_METRICAS = {
    "P_rot_dias": ("val.m.P_rot_dias", "val.u.dias"),
    "a_ua": ("val.m.a_ua", "val.u.ua"),
    "B_gauss": ("val.m.B_gauss", "val.u.gauss"),
    "e": ("val.m.e", None),
    "sentido_rotacion": ("val.m.sentido_rotacion", None),
}
_VALORES = {"prógrado": "val.v.prograde", "retrógrado": "val.v.retrograde"}


def _valor(v):
    """Texto mostrable de un valor; traduce solo las palabras conocidas."""
    if v is None:
        return "—"
    clave = _VALORES.get(v) if isinstance(v, str) else None
    return t(clave) if clave else str(v)


def render_validacion():
    """Prueba de consistencia: inicial (entrada) vs. simulado vs. real, con el tipo de cada comparación."""
    st.subheader(t("val.titulo"))
    st.caption(t("val.caption"))
    st.info(t("val.aviso"))

    if st.sidebar.button(t("val.boton")):
        st.session_state["resultados_validacion"] = validar_todos()
        st.session_state["resultados_magnetopausa"] = validar_magnetopausa()

    if "resultados_validacion" in st.session_state:
        resultados = st.session_state["resultados_validacion"]
        n_aprobados = sum(1 for r in resultados if r["aprueba"])
        rt = resumen_tipos(resultados)
        mp = st.session_state.get("resultados_magnetopausa") or []
        c1, c2, c3 = st.columns(3)
        c1.metric(t("val.metrica.aprobados"), f"{n_aprobados} / {len(resultados)}")
        c2.metric(t("val.metrica.entradas"), rt["entradas"])
        n_pred = rt["predicciones"] + len(mp)
        n_pred_ok = rt["predicciones_aprobadas"] + sum(1 for f in mp if f["aprueba"])
        c3.metric(t("val.metrica.predicciones"), f"{n_pred_ok} / {n_pred}")
        st.markdown("---")

        for r in resultados:
            estado_icono = "✅" if r["aprueba"] else "❌"
            with st.expander(f"{estado_icono} {r['nombre']}", expanded=not r["aprueba"]):
                if r["error_simulacion"]:
                    st.error(t("val.error_sim", error=r["error_simulacion"]))
                    continue
                if not r["metricas"]:
                    st.info(t("val.sin_metricas"))
                    continue
                filas = []
                for clave, m in r["metricas"].items():
                    k_etiqueta, k_unidad = _METRICAS.get(clave, (None, None))
                    etiqueta = t(k_etiqueta) if k_etiqueta else clave
                    unidad = t(k_unidad) if k_unidad else ""
                    filas.append({
                        t("val.col.metrica"): etiqueta + (f" ({unidad})" if unidad else ""),
                        t("val.col.inicial"): _valor(m.get("inicial")),
                        t("val.col.simulado"): _valor(m["simulado"]),
                        t("val.col.real"): _valor(m["real"]),
                        t("val.col.diferencia"): (
                            f"{m['error_relativo_pct']}%" if m.get("error_relativo_pct") is not None else "—"
                        ),
                        t("val.col.tipo"): t("val.tipo." + m.get("tipo", "entrada")),
                        t("val.col.aprueba"): "✅" if m["aprueba"] else "❌",
                    })
                st.dataframe(pd.DataFrame(filas), hide_index=True, use_container_width=True)

        _render_magnetopausa(mp)
        _render_calibracion()
        _render_escape()
        _render_vplanet()

        with st.expander(t("val.json.titulo")):
            st.caption(t("val.json.caption"))
            st.json(resultados)


def _render_calibracion():
    """Tierra-Luna: calibración comprobada (no predicción) y límite declarado (dic-2026)."""
    filas = calibracion_tierra_luna()
    detalle = next(f for f in filas if f["magnitud"] == "lod_detalle")
    st.markdown("---")
    st.markdown("#### " + t("val.cal.titulo"))
    st.caption(t("val.cal.caption", fuente=FUENTES_TIERRA_LUNA))
    tabla = [{
        t("val.cal.col.magnitud"): t("val.cal.m." + f["magnitud"]),
        t("val.cal.col.modelo"): f"{f['modelo']:g}",
        t("val.cal.col.real"): f"{f['real']:g}",
        t("val.cal.col.dif"): f"{f['error_relativo_pct']:+g} %",
        t("val.cal.col.tipo"): t("val.cal.tipo." + f["tipo"]),
    } for f in filas if f["magnitud"] != "lod_detalle"]
    st.dataframe(pd.DataFrame(tabla), hide_index=True, use_container_width=True)
    st.caption(t("val.cal.detalle", luna=format(detalle["luna"], "g"), sol=format(detalle["sol"], "g")))
    st.info(t("val.cal.aviso"))


def _render_escape():
    """Escape por viento estelar (Gunell et al. 2018): calibración y verificación, fuera del motor (dic-2026)."""
    st.markdown("---")
    st.markdown("#### " + t("val.esc.titulo"))
    st.caption(t("val.esc.caption", fuente=FUENTE_ESCAPE))
    tabla = [{
        t("val.esc.col.caso"): t("val.esc.c." + f["caso"]),
        t("val.esc.col.modelo"): f"{f['modelo']:g}",
        t("val.esc.col.real"): f"{f['real']:g}",
        t("val.esc.col.dif"): f"{f['error_relativo_pct']:+g} %",
        t("val.esc.col.tipo"): t("val.esc.tipo." + f["tipo"]),
    } for f in calibracion_escape()]
    st.dataframe(pd.DataFrame(tabla), hide_index=True, use_container_width=True)
    _grafico_escape()
    st.info(t("val.esc.aviso"))


@st.cache_data(show_spinner=False)
def _curva_escape_cache():
    return curva_escape()


def _grafico_escape():
    """Curva completa (como la Fig. 2a del artículo): escape total contra el momento magnético."""
    import plotly.graph_objects as go
    c = _curva_escape_cache()
    colores = {"Venus": "#1f77b4", "Tierra": "#2a2a2a", "Marte": "#d62728"}
    fig = go.Figure()
    for p, kg in c["planetas"].items():
        fig.add_trace(go.Scatter(x=c["momentos"], y=kg, mode="lines", name=t("val.esc.g." + p),
                                 line={"color": colores[p], "width": 2}))
    for nombre, m in c["marcas"].items():
        fig.add_vline(x=m, line_dash="dot", line_color="gray",
                      annotation_text=t("val.esc.g.marca." + nombre), annotation_position="top")
    fig.update_xaxes(type="log", title=t("val.esc.g.x"), exponentformat="power")
    fig.update_yaxes(title=t("val.esc.g.y"), rangemode="tozero")
    fig.update_layout(height=420, margin={"l": 10, "r": 10, "t": 40, "b": 10},
                      legend={"orientation": "h", "y": -0.25})
    st.plotly_chart(fig, use_container_width=True)
    st.caption(t("val.esc.g.caption"))


def _render_vplanet():
    """Verificación contra otro código (VPLanet): se muestra aparte porque no es una predicción."""
    st.markdown("---")
    st.markdown("#### " + t("val.vpl.titulo"))
    st.caption(t("val.vpl.caption"))
    filas = [{
        t("val.vpl.col.magnitud"): t("val.vpl.m." + f["magnitud"]),
        t("val.vpl.col.vplanet"): f["vplanet"],
        t("val.vpl.col.mhdint"): t("val.vpl.igual") if f["mhdint"] == "=" else f["mhdint"],
        t("val.vpl.col.dif"): f"{f['dif_max_pct']} %",
    } for f in VERIFICACION_VPLANET["filas"]]
    st.dataframe(pd.DataFrame(filas), hide_index=True, use_container_width=True)
    st.info(t("val.vpl.aviso"))


def _render_magnetopausa(filas):
    """Primeras predicciones independientes: magnetopausa del motor contra tamaños medidos por naves."""
    if not filas:
        return
    st.markdown("---")
    st.markdown("#### " + t("val.mp.titulo"))
    st.caption(t("val.mp.caption", fuente=FUENTE_MAGNETOPAUSA))
    tabla = []
    for f in filas:
        medido = f"{f['min']:g}" if f["min"] == f["max"] else f"{f['min']:g}–{f['max']:g}"
        tabla.append({
            t("val.mp.col.planeta"): f["nombre"],
            t("val.mp.col.modelo"): "—" if f["modelo"] is None else f"{f['modelo']:g}",
            t("val.mp.col.medido"): medido,
            t("val.mp.col.dif"): "—" if f["error_relativo_pct"] is None else f"{f['error_relativo_pct']:+g} %",
            t("val.mp.col.aprueba"): "✅" if f["aprueba"] else "❌",
        })
    st.dataframe(pd.DataFrame(tabla), hide_index=True, use_container_width=True)
    st.info(t("val.mp.aviso"))
