import re


PALETA = [
    "#B3CDFF",
    "#BFE3C0",
    "#FFE29A",
    "#F3B9C8",
    "#D6C4F1",
    "#F6C9A8",
    "#A8D5BA",
    "#E9B8D0",
]

OPCOES_PALETA = [
    (cor, nome)
    for cor, nome in zip(
        PALETA,
        (
            "Azul",
            "Verde",
            "Amarelo",
            "Rosa",
            "Lilás",
            "Pêssego",
            "Menta",
            "Malva",
        ),
    )
]


def cor_do_cronograma(cronograma):
    cor = cronograma.cor
    if cor in PALETA:
        return cor

    titulo = re.sub(r"\s+", " ", (cronograma.nome or cronograma.tema or "").strip())
    indice = sum(ord(caractere) for caractere in titulo) % len(PALETA)
    return PALETA[indice]
