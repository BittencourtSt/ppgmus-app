"""Textos explicativos gerados a partir dos dados (camada de análise).

Cada função recebe o DataFrame (já filtrado) e devolve uma frase com os
números calculados na hora. Quando o banco muda, o texto muda junto.

As colunas `tipos` e `assuntos` contêm listas: um trabalho pode ter várias
categorias, então ele é contado UMA vez em cada categoria que possui. Por isso
as barras somam mais do que o número de trabalhos, e os percentuais dizem
"dos trabalhos, quantos têm esta categoria" (não são fatias de um todo).
"""

from ppgmus.analise.contagens import (contar_assuntos_juntos, contar_categorias, contar_cruzamento,
                                      producao_por_ano, ranking_orientadores)


def _pct(parte, total):
    return f"{100 * parte / total:.1f}".replace(".", ",") + "%"


def _plural(n, singular, plural):
    return f"{n} {singular if n == 1 else plural}"


# ---------------------------------------------------------------------------
def texto_producao(df):
    contagem = producao_por_ano(df)
    if contagem.empty:
        return "Não há trabalhos com data válida para os filtros selecionados."
    ano_max, ano_min = int(contagem.idxmax()), int(contagem.idxmin())
    frase = (
        f"Entre {int(contagem.index.min())} e {int(contagem.index.max())}, "
        f"{_plural(int(contagem.sum()), 'trabalho tem', 'trabalhos têm')} data válida. "
        f"O ano de maior produção foi {ano_max} "
        f"({_plural(int(contagem.max()), 'trabalho', 'trabalhos')}) e o de menor foi "
        f"{ano_min} ({_plural(int(contagem.min()), 'trabalho', 'trabalhos')})."
    )
    if ano_min == int(contagem.index.max()):
        frase += " O ano mais recente pode estar incompleto."
    sem_data = int(df["ano"].isna().sum())
    if sem_data:
        frase += f" {_plural(sem_data, 'trabalho está', 'trabalhos estão')} sem data válida."
    return frase


def texto_categoria(df, coluna, rotulo):
    total = len(df)
    if total == 0:
        return "Nenhum trabalho para os filtros selecionados."
    contagem = contar_categorias(df, coluna)
    if contagem.empty:
        return f"Nenhum trabalho foi classificado quanto a {rotulo} até o momento."
    nomes = list(contagem.index)
    n0 = int(contagem.iloc[0])
    frase = (
        f"A categoria mais frequente de {rotulo} é “{nomes[0]}”, presente em "
        f"{_plural(n0, 'trabalho', 'trabalhos')} ({_pct(n0, total)} dos trabalhos)."
    )
    if len(nomes) > 1:
        frase += (
            f" Em seguida vem “{nomes[1]}” ({int(contagem.iloc[1])})"
            + (f" e “{nomes[2]}” ({int(contagem.iloc[2])})" if len(nomes) > 2 else "")
            + "."
        )
    frase += (" Como cada trabalho pode ter mais de uma categoria, os percentuais e as barras "
              "não somam 100% do total.")
    sem = total - int(df[coluna].map(len).gt(0).sum())
    if sem:
        frase += (f" {_plural(sem, 'trabalho ainda não foi classificado',
                              'trabalhos ainda não foram classificados')}.")
    return frase


def texto_cruzamento(df):
    pares = contar_cruzamento(df)
    if not pares:
        return "Ainda não há trabalhos com tipo e assunto classificados ao mesmo tempo."
    (assunto, tipo), n = pares.most_common(1)[0]
    com_ambos = int((df["tipos"].map(len).gt(0) & df["assuntos"].map(len).gt(0)).sum())
    return (
        f"A combinação mais comum é “{assunto}” em pesquisas do tipo “{tipo}”, com "
        f"{_plural(n, 'trabalho', 'trabalhos')}. Foram consideradas {com_ambos} "
        f"dissertações com os dois campos classificados; um trabalho com várias "
        f"categorias aparece em mais de uma combinação."
    )


def texto_assuntos_juntos(df):
    com_varios = int(df["assuntos"].map(len).ge(2).sum())
    pares = contar_assuntos_juntos(df)
    if not pares:
        return ("Nenhum trabalho tem dois ou mais assuntos ao mesmo tempo, "
                "então ainda não há combinações de assuntos para mostrar.")
    (a, b), n = pares.most_common(1)[0]
    return (
        f"{_plural(com_varios, 'trabalho tem', 'trabalhos têm')} mais de um assunto "
        f"({_pct(com_varios, len(df))} do total). O par de assuntos que mais aparece junto é "
        f"“{a}” com “{b}”, em {_plural(n, 'trabalho', 'trabalhos')}."
    )


def texto_orientadores(df):
    contagem = df["orientador"].dropna().value_counts()
    if contagem.empty:
        return "Não há orientadores registrados para os filtros selecionados."
    top = ranking_orientadores(df, 5)
    return (
        f"{_plural(len(contagem), 'orientador(a) aparece', 'orientadores(as) aparecem')} nos dados. "
        f"{contagem.index[0]} lidera, com {_plural(int(contagem.iloc[0]), 'orientação', 'orientações')}. "
        f"Os {len(top)} primeiros somam {int(top.sum())} "
        f"({_pct(int(top.sum()), int(contagem.sum()))} das orientações registradas)."
    )
