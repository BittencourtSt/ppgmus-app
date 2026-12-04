"""Peças visuais reutilizáveis em HTML: cabeçalho, cartões de número, notas, estados vazios."""
from __future__ import annotations

from html import escape

import streamlit as st


def cabecalho(titulo: str, subtitulo: str = "", selo: str = "") -> None:
    selo_html = f'<span class="ppg-hero-selo">{escape(selo)}</span><br>' if selo else ""
    sub_html = f"<p>{escape(subtitulo)}</p>" if subtitulo else ""
    st.markdown(f'<div class="ppg-hero">{selo_html}<h1>{escape(titulo)}</h1>{sub_html}</div>',
                unsafe_allow_html=True)


def titulo_secao(titulo: str, descricao: str = "") -> None:
    desc = f"<p>{escape(descricao)}</p>" if descricao else ""
    st.markdown(f'<div class="ppg-secao"><h3>{escape(titulo)}</h3>{desc}</div>', unsafe_allow_html=True)


def cartao_numero(rotulo: str, valor, detalhe: str = "", destaque: bool = False) -> None:
    classe = "ppg-kpi ambar" if destaque else "ppg-kpi"
    st.markdown(
        f'<div class="{classe}"><span class="ppg-kpi-rotulo">{escape(rotulo)}</span>'
        f'<span class="ppg-kpi-valor">{escape(str(valor))}</span>'
        f'<span class="ppg-kpi-detalhe">{escape(detalhe)}</span></div>',
        unsafe_allow_html=True)


def nota_leitura(texto: str) -> None:
    """Texto explicativo calculado a partir dos dados, mostrado sob cada gráfico."""
    st.markdown(f'<div class="ppg-nota"><strong>Leitura do gráfico.</strong> {escape(texto)}</div>',
                unsafe_allow_html=True)


def estado_vazio(titulo: str, texto: str) -> None:
    st.markdown(f'<div class="ppg-vazio"><h3>{escape(titulo)}</h3><p>{escape(texto)}</p></div>',
                unsafe_allow_html=True)


def selo_status(status: str) -> str:
    """HTML do selo de situação da classificação."""
    rotulos = {"pendente": "sem sugestão", "sugerido": "sugestão automática", "confirmado": "confirmado"}
    return f'<span class="ppg-selo ppg-selo-{escape(status)}">{escape(rotulos.get(status, status))}</span>'


def chips(valores) -> str:
    return "".join(f'<span class="ppg-chip">{escape(str(v))}</span>' for v in valores)
