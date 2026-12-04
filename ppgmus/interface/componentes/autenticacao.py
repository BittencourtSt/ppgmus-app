"""Proteção por senha das páginas que alteram o banco."""
from __future__ import annotations

import hmac

import streamlit as st

from ppgmus.interface.componentes.cartoes import estado_vazio
from ppgmus.nucleo.configuracao import Configuracao


def exigir_senha(configuracao: Configuracao) -> bool:
    """Mostra o campo de senha e devolve True só quando o acesso está liberado.

    Sem `ADMIN_PASSWORD` configurada, não há senha (uso local). Com ela, a página só abre
    depois da senha correta, que fica guardada na sessão do navegador.
    """
    if not configuracao.exige_senha or st.session_state.get("autenticado"):
        return True
    estado_vazio("Área restrita", "Esta página altera o banco de dados e exige a senha de edição.")
    _, centro, _ = st.columns([1, 1.2, 1])
    with centro:
        entrada = st.text_input("Senha de edição", type="password")
        if entrada and hmac.compare_digest(str(entrada), str(configuracao.admin_password)):
            st.session_state["autenticado"] = True
            st.rerun()
        elif entrada:
            st.error("Senha incorreta.")
    return False
