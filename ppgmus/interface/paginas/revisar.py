"""Revisão da classificação, um trabalho por vez."""
from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from ppgmus.interface.componentes.autenticacao import exigir_senha
from ppgmus.interface.componentes.cartoes import cabecalho, chips, estado_vazio, selo_status
from ppgmus.interface.dependencias import carregar_trabalhos, limpar_cache_dados, obter_servicos
from ppgmus.modelos.tabelas import STATUS_CONFIRMADO


def renderizar() -> None:
    cabecalho("Revisar classificação",
              "Confirme ou corrija o tipo de pesquisa e o assunto sugeridos para cada trabalho.",
              selo="Administração")
    servicos = obter_servicos()
    if not exigir_senha(servicos.configuracao):
        return
    df = carregar_trabalhos()
    if df.empty:
        estado_vazio("O banco está vazio", "Importe uma planilha antes de revisar.")
        return

    confirmados = int((df["status"] == STATUS_CONFIRMADO).sum())
    st.progress(confirmados / len(df), text=f"{confirmados} de {len(df)} trabalhos confirmados")
    st.caption("Cada trabalho abre com a sugestão automática já marcada. Corrija o que for necessário "
               "(pode escolher várias categorias, ou nenhuma) e clique em “Confirmar e próximo”.")

    filtro = st.radio("Mostrar", ["A revisar (sugeridos e pendentes)", "Todos"], horizontal=True)
    so_a_revisar = filtro.startswith("A revisar")
    fila = df[df["status"] != STATUS_CONFIRMADO] if so_a_revisar else df
    if fila.empty:
        st.success("Tudo revisado!")
        return

    chave_pos = f"pos_{filtro}"
    pos = min(st.session_state.get(chave_pos, 0), len(fila) - 1)
    trabalho = fila.iloc[pos]
    tid = int(trabalho["id"])

    ano = "" if pd.isna(trabalho["ano"]) else f" · {int(trabalho['ano'])}"
    autor = escape(trabalho["autor"] or "autor(a) não informado(a)")
    orientador = escape(trabalho["orientador"] or "não informada")
    palavras = [p.strip() for p in (trabalho["palavras_chave"] or "").split(";") if p.strip()]
    st.markdown(
        f'<div class="ppg-cartao"><span class="ppg-meta">Trabalho {pos + 1} de {len(fila)} · '
        f'{selo_status(trabalho["status"])}</span>'
        f'<h3>{escape(trabalho["titulo"])}</h3>'
        f'<div class="ppg-meta">{autor} · orientação: {orientador}{ano}</div>'
        f'<div style="margin-top:.5rem">{chips(palavras)}</div></div>',
        unsafe_allow_html=True)
    with st.expander("Resumo", expanded=True):
        st.write(trabalho["resumo"] if isinstance(trabalho["resumo"], str) else "(sem resumo)")

    atuais_t, atuais_a = list(trabalho["tipos"]), list(trabalho["assuntos"])
    opcoes_t = servicos.classificacao.categorias_tipo()
    opcoes_a = servicos.classificacao.categorias_assunto()
    # a chave muda quando a classificação no banco muda, para o formulário nunca ficar desatualizado
    sufixo = f"{tid}_{'|'.join(atuais_t)}_{'|'.join(atuais_a)}"
    col_t, col_a = st.columns(2)
    tipos = col_t.multiselect("Tipo(s) de pesquisa", opcoes_t + [c for c in atuais_t if c not in opcoes_t],
                              default=atuais_t, key=f"rev_t_{sufixo}")
    assuntos = col_a.multiselect("Assunto(s)", opcoes_a + [c for c in atuais_a if c not in opcoes_a],
                                 default=atuais_a, key=f"rev_a_{sufixo}")

    b1, b2, b3 = st.columns([1, 1, 2])
    if b1.button("Anterior", disabled=pos == 0, icon=":material/arrow_back:"):
        st.session_state[chave_pos] = pos - 1
        st.rerun()
    if b2.button("Pular", disabled=pos >= len(fila) - 1, icon=":material/arrow_forward:"):
        st.session_state[chave_pos] = pos + 1
        st.rerun()
    if b3.button("Confirmar e próximo", type="primary", icon=":material/check:"):
        servicos.classificacao.confirmar_revisao(tid, tipos, assuntos)
        limpar_cache_dados()
        # na fila "A revisar" o trabalho confirmado sai da fila, então a mesma posição já é o próximo
        st.session_state[chave_pos] = pos if so_a_revisar else pos + 1
        st.rerun()
