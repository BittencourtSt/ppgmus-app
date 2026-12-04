"""Ponte entre a interface e os serviços.

As páginas não criam conexões nem serviços: pedem a este módulo. A conexão é criada uma única
vez por processo (`cache_resource`) e a lista de trabalhos fica em cache até uma página
alterar o banco e chamar `limpar_cache_dados()`.
"""
import pandas as pd
import streamlit as st

from ppgmus.servicos import Servicos, construir_servicos


@st.cache_resource(show_spinner=False)
def obter_servicos() -> Servicos:
    return construir_servicos()


@st.cache_data(ttl=300, show_spinner=False)
def carregar_trabalhos() -> pd.DataFrame:
    return obter_servicos().trabalhos.listar()


@st.cache_data(ttl=300, show_spinner=False)
def carregar_estatisticas_revisao() -> pd.DataFrame:
    return obter_servicos().classificacao.estatisticas_revisao()


def limpar_cache_dados() -> None:
    carregar_trabalhos.clear()
    carregar_estatisticas_revisao.clear()
