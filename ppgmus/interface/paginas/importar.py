"""Importação de planilha (a planilha corrigida pelo notebook do Colab)."""
from __future__ import annotations

import streamlit as st

from ppgmus.interface.componentes.autenticacao import exigir_senha
from ppgmus.interface.componentes.cartoes import cabecalho, cartao_numero, titulo_secao
from ppgmus.interface.dependencias import limpar_cache_dados, obter_servicos


def renderizar() -> None:
    cabecalho("Importar planilha", "Carregue dissertações no banco a partir de um arquivo .xlsx ou .csv.",
              selo="Administração")
    servicos = obter_servicos()
    if not exigir_senha(servicos.configuracao):
        return
    importacao = servicos.importacao

    titulo_secao("1. Enviar o arquivo",
                 "Use a planilha já corrigida pelo notebook (PPGMUS_dados_corrigidos.xlsx). Trabalhos "
                 "que já estão no banco (mesmo título e autor) são ignorados, então é seguro enviar "
                 "a planilha inteira de novo.")
    arquivo = st.file_uploader("Planilha (.xlsx ou .csv)", type=["xlsx", "csv"], label_visibility="collapsed")
    if arquivo is None:
        return

    df = importacao.ler_arquivo(arquivo, arquivo.name)
    ausentes = importacao.colunas_ausentes(df)
    deslocadas = int(importacao.linhas_deslocadas(df).sum())

    titulo_secao("2. Conferir")
    c1, c2, c3 = st.columns(3)
    with c1:
        cartao_numero("Linhas lidas", len(df), arquivo.name)
    with c2:
        cartao_numero("Colunas obrigatórias", "ok" if not ausentes else "faltam",
                      ", ".join(ausentes) if ausentes else "Titulo e Autores presentes", destaque=bool(ausentes))
    with c3:
        cartao_numero("Linhas com colunas deslocadas", deslocadas,
                      "serão puladas" if deslocadas else "nenhuma", destaque=bool(deslocadas))
    st.write("")
    st.dataframe(df.head(8), hide_index=True, width="stretch")
    if ausentes:
        st.error(f"A planilha precisa ter as colunas: {', '.join(ausentes)}.")
        return

    titulo_secao("3. Importar")
    if st.button("Importar para o banco", type="primary", icon=":material/upload:"):
        try:
            with st.spinner("Importando... aguarde e não clique de novo até aparecer a mensagem."):
                resultado = importacao.importar_planilha(df)
        except ValueError as erro:
            st.error(str(erro))
            return
        limpar_cache_dados()
        st.success(f"{resultado.novos} trabalhos novos importados; {resultado.ignorados} já existiam "
                   "(ou estavam sem título).")
        if resultado.linhas_deslocadas:
            st.warning(f"{len(resultado.linhas_deslocadas)} linha(s) com colunas deslocadas foram "
                       "puladas. Corrija na planilha e importe de novo: "
                       + "; ".join(resultado.linhas_deslocadas))
        if resultado.datas_invalidas:
            st.warning(f"{resultado.datas_invalidas} data(s) inválida(s) foram deixadas em branco.")
        if resultado.novos:
            st.info("As classificações dos trabalhos novos são sugestões automáticas. Confirme-as na "
                    "página “Revisar classificação”.")
