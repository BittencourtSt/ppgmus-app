"""Gráficos Altair com a identidade visual do aplicativo. Só desenham; os números vêm da análise."""
from __future__ import annotations

import altair as alt
import pandas as pd

from ppgmus.analise.contagens import contar_assuntos_juntos, contar_cruzamento, producao_por_ano
from ppgmus.interface.estilos import AMBAR, GRADE, PETROLEO, PETROLEO_CLARO, TEXTO, TEXTO_SUAVE


def _estilizar(grafico):
    return (grafico
            .configure_view(strokeWidth=0)
            .configure(background="transparent")
            .configure_axis(labelColor=TEXTO, titleColor=TEXTO_SUAVE, gridColor=GRADE,
                            domainColor="#CFC9BC", tickColor="#CFC9BC", labelFontSize=12,
                            titleFontSize=12, titleFontWeight="normal", labelLimit=320)
            .configure_legend(labelColor=TEXTO, titleColor=TEXTO_SUAVE))


def _barras_horizontais(serie: pd.Series, cor: str, rotulo: str):
    d = serie.reset_index()
    d.columns = ["categoria", "n"]
    base = alt.Chart(d).encode(
        y=alt.Y("categoria:N", sort="-x", title=None),
        x=alt.X("n:Q", title=rotulo, axis=alt.Axis(tickMinStep=1)))
    barras = base.mark_bar(color=cor, cornerRadiusEnd=4, size=18).encode(tooltip=["categoria", "n"])
    numeros = base.mark_text(align="left", dx=5, color=TEXTO, fontSize=12).encode(text="n:Q")
    return _estilizar((barras + numeros).properties(height=max(120, 30 * len(d))))


def grafico_anos(df: pd.DataFrame):
    contagem = producao_por_ano(df)
    d = contagem.reset_index()
    d.columns = ["ano", "n"]
    base = alt.Chart(d).encode(x=alt.X("ano:O", title="Ano de defesa", axis=alt.Axis(labelAngle=0)),
                               y=alt.Y("n:Q", title="Trabalhos", axis=alt.Axis(tickMinStep=1)))
    barras = base.mark_bar(color=PETROLEO, cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        tooltip=["ano", "n"])
    numeros = base.mark_text(dy=-8, color=TEXTO, fontSize=12).encode(text="n:Q")
    return _estilizar((barras + numeros).properties(height=300))


def grafico_categorias(contagem: pd.Series, rotulo: str):
    return _barras_horizontais(contagem, PETROLEO, "Trabalhos")


def grafico_orientadores(contagem: pd.Series):
    return _barras_horizontais(contagem, PETROLEO, "Dissertações orientadas")


def grafico_assuntos_juntos(df: pd.DataFrame, limite: int = 10):
    pares = contar_assuntos_juntos(df)
    if not pares:
        return None
    serie = pd.Series({f"{a} + {b}": n for (a, b), n in pares.most_common(limite)})
    return _barras_horizontais(serie, AMBAR, "Trabalhos")


def grafico_cruzamento(df: pd.DataFrame):
    pares = contar_cruzamento(df)
    if not pares:
        return None
    d = pd.DataFrame([{"assunto": a, "tipo": t, "n": n} for (a, t), n in pares.items()])
    eixos = dict(
        x=alt.X("tipo:N", title="Tipo de pesquisa",
                axis=alt.Axis(labelAngle=-30, labelOverlap=False)),
        y=alt.Y("assunto:N", title="Assunto",
                axis=alt.Axis(labelOverlap=False)))
    calor = alt.Chart(d).mark_rect(cornerRadius=3).encode(
        color=alt.Color("n:Q", title="Trabalhos", scale=alt.Scale(range=[PETROLEO_CLARO, PETROLEO])),
        tooltip=["assunto", "tipo", "n"], **eixos)
    numeros = alt.Chart(d).mark_text(fontSize=12).encode(
        text="n:Q",
        color=alt.condition(alt.datum.n > d["n"].max() / 2, alt.value("white"), alt.value(TEXTO)),
        **eixos)
    return _estilizar((calor + numeros).properties(height=max(220, 36 * d["assunto"].nunique())))
