from ppgmus.analise.contagens import contar_categorias, resumo_geral
from ppgmus.analise.filtros import aplicar
from ppgmus.modelos.esquemas import Filtros, NovoTrabalho
from ppgmus.modelos.tabelas import STATUS_CONFIRMADO, STATUS_SUGERIDO


def test_importacao_ignora_duplicados_marcador_e_data_invalida(servicos, planilha):
    r = servicos.importacao.importar_planilha(planilha)
    assert (r.novos, r.ignorados, r.datas_invalidas) == (2, 2, 1)
    df = servicos.trabalhos.listar()
    assert df["orientador"].dropna().nunique() == 1
    assert (df["status"] == STATUS_SUGERIDO).all()


def test_importar_duas_vezes_nao_duplica(servicos, planilha):
    servicos.importacao.importar_planilha(planilha)
    assert servicos.importacao.importar_planilha(planilha).novos == 0


def test_cadastro_manual_com_duas_facetas_fica_confirmado(servicos):
    servicos.trabalhos.cadastrar([NovoTrabalho(titulo="T", autor="A", tipos=["Outro"], assuntos=["Outro"])])
    assert servicos.trabalhos.listar().iloc[0]["status"] == STATUS_CONFIRMADO


def test_revisao_confirma_e_permite_varias_categorias(servicos, planilha):
    servicos.importacao.importar_planilha(planilha)
    tid = int(servicos.trabalhos.listar().iloc[0]["id"])
    cats = servicos.classificacao.categorias_assunto()[:4]
    servicos.classificacao.confirmar_revisao(tid, ["Outro"], cats)
    linha = servicos.trabalhos.listar().iloc[0]
    assert linha["status"] == STATUS_CONFIRMADO and len(linha["assuntos"]) == 4


def test_analise_e_filtros(servicos, planilha):
    servicos.importacao.importar_planilha(planilha)
    df = servicos.trabalhos.listar()
    assert resumo_geral(df)["total"] == 2
    assert not contar_categorias(df, "tipos").empty
    assert len(aplicar(df, Filtros(so_confirmados=True))) == 0


def test_estatisticas_comparam_sugestao_com_revisao(servicos, planilha):
    servicos.importacao.importar_planilha(planilha)
    df = servicos.trabalhos.listar()
    vazio = servicos.classificacao.estatisticas_revisao()
    assert int(vazio["Revisados"].sum()) == 0
    a, b = df.iloc[0], df.iloc[1]
    # confirma o primeiro exatamente como sugerido e altera o assunto do segundo
    servicos.classificacao.confirmar_revisao(int(a["id"]), list(a["tipos"]), list(a["assuntos"]))
    servicos.classificacao.confirmar_revisao(int(b["id"]), list(b["tipos"]), ["Outro"])
    est = servicos.classificacao.estatisticas_revisao().set_index("Faceta")
    assert est.loc["Assunto", "Revisados"] == 2 and est.loc["Assunto", "Mantidos"] == 1
    assert est.loc["Tipo de pesquisa", "Mantidos"] == 2
    assert est.loc["Trabalho inteiro (as duas facetas)", "Mantidos"] == 1
