"""Esquema de classificação e regras de sugestão automática (classificação MISTA).

O código sugere o tipo de pesquisa e o assunto de cada trabalho; a pessoa
revisa e confirma na página "Revisar classificação".pip
"""
import re

from ppgmus.dominio.texto import sem_acentos

NAO_CLASSIFICADO = "Não classificado"
OUTRO = "Outro"

# ---------------------------------------------------------------------------
# Categorias (nome exibido -> padrões que indicam a categoria)
# ---------------------------------------------------------------------------
TIPOS = {
    "Estudo de caso": ["estudo de caso", "estudos de caso"],
    "Pesquisa-ação": ["pesquisa-acao", "pesquisa acao"],
    "Revisão bibliográfica ou de literatura": [
        "revisao de literatura", "revisao sistematica", "revisao bibliografica",
        "revisao integrativa", "pesquisa bibliografica", "levantamento bibliografico",
        "mapeamento sistematico", "estado da arte",
    ],
    "Pesquisa documental ou histórica": [
        "pesquisa historica", "pesquisa documental", "analise documental",
        "levantamento historico", "documentos historicos", "catalogacao", "acervo",
    ],
    "Pesquisa de campo (entrevistas, questionários, observação)": [
        "questionario", "entrevista", "pesquisa de campo", "grupo focal", "survey",
        "observacao participante", "pesquisa qualitativa",
    ],
    "Pesquisa narrativa ou biográfica": [
        "pesquisa narrativa", "historia de vida", "historias de vida", "narrativa",
        "biografia", "trajetoria", "historia oral", "memoria",
    ],
    "Pesquisa artística (baseada na prática)": [
        "pesquisa artistica", "pesquisa baseada na pratica", "pratica artistica",
        "pesquisa-criacao", "pesquisa criacao", "pesquisa performativa", "autoetnograf",
        "processo criativo", "processo de preparacao", "recital",
    ],
    "Relato de experiência": [
        "relato de experiencia", "relato de pratica", "relato de performance",
        "relato da", "relato do", "relato sobre",
    ],
    "Análise musical": [
        "analise musical", "analise interpretativa", "analise estrutural",
        "analise harmonica", "analise formal", "analise da obra", "analise das obras",
        "analise de obra", "analise de uma obra", "analise de obras", "aspectos analiticos",
    ],
    "Proposta pedagógica ou de produto": [
        "proposta pedagogica", "propostas pedagogicas", "proposta didatica",
        "material didatico", "metodo de ensino", "sequencia didatica",
        "proposta de ensino", "estrategias de ensino", "metodologia de ensino",
        "produto educacional",
    ],
}

ASSUNTOS = {
    "Educação musical e pedagogia": [
        "educacao musical", "pedagog", "ensin", "aprendiz", "didatic",
        "professor", "aula", "licenciand", "licenciatura", "docente",
        "formacao de professores", "formacao docente",
    ],
    "Performance e interpretação": [
        "performance", "interpreta", "execucao", "recital",
    ],
    "Técnica instrumental e técnicas estendidas": [
        "tecnicas estendidas", "tecnica instrumental", "tecnica", "digitacao",
        "articulacao", "estudo tecnico",
    ],
    "Regência e prática coral/orquestral": [
        "regencia", "regente", "coral", "orquestra", "canto coral",
    ],
    "Música brasileira e popular": [
        "musica brasileira", "musica popular", "choro", "samba", "armorial",
        "baiao", "forro", "nordest", "regional", "brasileir",
    ],
    "Canto e voz": ["canto", "cantor", "voz", "vocal"],
    "Saúde do músico": [
        "saude", "lesao", "lesoes", "doenca", "ocupacional", "ergonomi",
        "ansiedade",
    ],
    "Tecnologia e gravação": [
        "gravacao", "audio", "tecnologia", "digital", "software", "algoritm",
        "estudio", "midi",
    ],
    "Composição e criação": ["composicao", "compositor", "criacao", "improvis"],
    "Musicologia e análise": [
        "musicologia", "analise", "historic", "partitura", "edicao critica",
    ],
    "Inclusão e acessibilidade": [
        "inclusao", "deficiencia", "acessibilidade", "surdez",
    ],
}

# Peso de cada campo na pontuação e pontuação mínima para sugerir algo
PESOS = {"titulo": 4, "palavras_chave": 4, "resumo": 1}
LIMIAR = 2             # assunto: precisa de pelo menos 2 pontos
LIMIAR_TIPO = 1        # tipo de pesquisa: o método costuma ser citado uma única vez no resumo
LIMITE_CATEGORIAS = 3  # máximo de tipos e de assuntos sugeridos por trabalho
RELATIVO = 0.5         # uma categoria precisa ter >= 50% dos pontos da primeira colocada


def _compilar(dicionario):
    return {
        categoria: [re.compile(r"\b" + re.escape(p)) for p in padroes]
        for categoria, padroes in dicionario.items()
    }


_TIPOS_RE = _compilar(TIPOS)
_ASSUNTOS_RE = _compilar(ASSUNTOS)


def _melhores_categorias(padroes_por_categoria, campos, limite=LIMITE_CATEGORIAS, limiar=LIMIAR):
    """Devolve até LIMITE_CATEGORIAS categorias, da mais para a menos pontuada.

    Uma categoria só entra se (a) passar do LIMIAR de pontos e (b) tiver pelo menos
    RELATIVO (50%) da pontuação da primeira colocada. A regra (b) evita que um
    trabalho ganhe categorias de "enfeite" só porque uma palavra apareceu uma vez.
    """
    placar = {}
    for categoria, padroes in padroes_por_categoria.items():
        total = 0
        for campo, texto in campos.items():
            # conta as ocorrências de TODOS os padrões da categoria, com teto de 3 por campo,
            # para que categorias com muitos padrões não ganhem vantagem só por isso
            ocorrencias = sum(len(p.findall(texto)) for p in padroes)
            total += PESOS[campo] * min(ocorrencias, 3)
        placar[categoria] = total
    validas = {c: p for c, p in placar.items() if p >= limiar}
    if not validas:
        return []
    maximo = max(validas.values())
    escolhidas = [c for c, p in validas.items() if p >= RELATIVO * maximo]
    escolhidas.sort(key=lambda c: -validas[c])
    return escolhidas[:limite]


def sugerir(titulo, resumo, palavras_chave, limite=LIMITE_CATEGORIAS):
    """Devolve (tipos, assuntos): duas listas, cada uma com 0 a 3 categorias."""
    campos = {
        "titulo": sem_acentos(titulo),
        "palavras_chave": sem_acentos(palavras_chave),
        "resumo": sem_acentos(resumo),
    }
    return (
        _melhores_categorias(_TIPOS_RE, campos, limite, LIMIAR_TIPO),
        _melhores_categorias(_ASSUNTOS_RE, campos, limite),
    )
