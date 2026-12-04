import pandas as pd
import pytest

from ppgmus.nucleo.configuracao import Configuracao
from ppgmus.servicos import construir_servicos


@pytest.fixture
def servicos(tmp_path):
    return construir_servicos(Configuracao(database_url=f"sqlite:///{tmp_path/'t.db'}"))


@pytest.fixture
def planilha():
    return pd.DataFrame({
        "Titulo": ["Estudo de caso sobre regência coral", "Análise da obra para violão", "Estudo de caso sobre regência coral", "-"],
        "Autores": ["Silva, Ana", "Souza, Bia", "Silva, Ana", "X"],
        "Orientador": ["maria  lima", "Maria Lima", "-", "-"],
        "Data": ["2020-05-01", "1850-01-01", "2020-05-01", None],
        "Palavras-chave": ["regência; coro", "violão; análise", None, None],
        "Resumo": ["Estudo de caso de um coro.", "Análise da obra.", None, None],
    })
