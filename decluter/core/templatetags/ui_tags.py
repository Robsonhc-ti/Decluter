import hashlib
import re

from django import template

from cronogramas.cores import cor_do_cronograma

register = template.Library()

_CORES_PASTEL = (
    "blue",
    "green",
    "yellow",
    "pink",
    "lilac",
    "peach",
    "mint",
    "rose",
)


@register.filter
def cor_do_nome(valor):
    nome = str(valor or "")
    indice = hashlib.sha256(nome.encode("utf-8")).digest()[0] % len(_CORES_PASTEL)
    return f"var(--color-pastel-{_CORES_PASTEL[indice]})"


@register.filter
def cor_cronograma(cronograma):
    return cor_do_cronograma(cronograma)


@register.filter
def iniciais(valor):
    partes = [parte for parte in re.split(r"[\W_]+", str(valor or "").strip()) if parte]
    if not partes:
        return "?"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return f"{partes[0][0]}{partes[1][0]}".upper()
