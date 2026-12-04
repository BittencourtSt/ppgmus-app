"""Barra lateral de filtros do painel."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from ppgmus.analise.filtros import opcoes
from ppgmus.modelos.esquemas import Filtros


def barra_filtros(df: pd.DataFrame) -> Filtros:
    """Desenha os filtros na barra lateral e devolve o que a pessoa escolheu."""
    possiveis = opcoes(df)
    st.sidebar.markdown("### Filtros")
    filtros = Filtros()
    anos = possiveis["anos"]
    if anos and anos[0] < anos[1]:
        faixa = st.sidebar.slider("Período (ano de defesa)", anos[0], anos[1], anos)
        if faixa != anos:
            filtros.periodo = faixa
    filtros.orientadores = st.sidebar.multiselect("Orientador(a)", possiveis["orientadores"])
    filtros.assuntos = st.sidebar.multiselect("Assunto", possiveis["assuntos"])
    filtros.tipos = st.sidebar.multiselect("Tipo de pesquisa", possiveis["tipos"])
    filtros.so_confirmados = st.sidebar.toggle("Somente classificações confirmadas")
    return filtros
