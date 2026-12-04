import pandas as pd

from ppgmus.dominio.texto import gerar_chave, normalizar_valor, unificar_variantes
from ppgmus.classificacao.regras import sugerir, LIMITE_CATEGORIAS


def test_marcador_ausente_vira_vazio():
    assert normalizar_valor("-") is None and normalizar_valor("  ") is None and normalizar_valor(float("nan")) is None


def test_chave_ignora_acentos_e_caixa():
    assert gerar_chave("Regência", "Ana") == gerar_chave("regencia", "ANA")


def test_variantes_de_nome_unificadas():
    s = unificar_variantes(pd.Series(["Maria Lima", "maria lima", "Maria Lima"]))
    assert s.nunique() == 1


def test_sugestao_respeita_limite():
    tipos, assuntos = sugerir("Estudo de caso sobre regência", "estudo de caso de um coro", "regência; coro")
    assert len(tipos) <= LIMITE_CATEGORIAS and len(assuntos) <= LIMITE_CATEGORIAS
