"""Identidade visual: paleta de cores e CSS do aplicativo."""
from pathlib import Path

import streamlit as st

PETROLEO = "#0F5C6B"
PETROLEO_ESCURO = "#0B3F4A"
PETROLEO_CLARO = "#E3F0F2"
AMBAR = "#D9962B"
TEXTO = "#1F2933"
TEXTO_SUAVE = "#5B6770"
GRADE = "#E8E4DA"

_CSS = Path(__file__).with_name("tema.css")


def aplicar_estilos() -> None:
    """Injeta o CSS do tema. Deve ser chamado uma vez no início de cada execução."""
    st.markdown(f"<style>{_CSS.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
