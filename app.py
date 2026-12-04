"""Mapa da produção do PPGMUS-UFRN: ponto de entrada da aplicação Streamlit.

Rodar localmente:  streamlit run app.py

Este arquivo só monta a navegação. Cada tela está em ppgmus/interface/paginas, e as regras de
negócio, em ppgmus/servicos.
"""
import streamlit as st

from ppgmus.interface.estilos import aplicar_estilos
from ppgmus.interface.paginas import adicionar, importar, painel, revisar, sobre

st.set_page_config(page_title="Mapa da produção do PPGMUS", page_icon=":material/library_music:",
                   layout="wide")
aplicar_estilos()

navegacao = st.navigation({
    "Análise": [
        st.Page(painel.renderizar, title="Painel", icon=":material/insights:", url_path="painel", default=True),
        st.Page(sobre.renderizar, title="Sobre o projeto", icon=":material/info:", url_path="sobre"),
    ],
    "Administração": [
        st.Page(importar.renderizar, title="Importar planilha", icon=":material/upload_file:", url_path="importar"),
        st.Page(adicionar.renderizar, title="Adicionar trabalho", icon=":material/add_circle:", url_path="adicionar"),
        st.Page(revisar.renderizar, title="Revisar classificação", icon=":material/rate_review:", url_path="revisar"),
    ],
})
st.sidebar.markdown(
    '<div class="ppg-rodape">Trabalho de conclusão de curso<br>Sistemas para Internet · IFRN<br>'
    'Dados: PPGMUS-UFRN</div>', unsafe_allow_html=True)
navegacao.run()
