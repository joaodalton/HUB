"""Funções compartilhadas pelos scripts de prospecção do HUB.

Só biblioteca padrão. Nenhuma dependência externa.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from typing import Iterable, Sequence

# CNAEs que costumam identificar operações de geração distribuída,
# comercialização ou integração solar. Ajuste se o seu ICP mudar.
CNAES_ALVO: dict[str, str] = {
    "3511501": "Geração de energia elétrica",
    "3513100": "Comercialização de energia elétrica",
    "4321500": "Instalação e manutenção elétrica",
    "7112000": "Serviços de engenharia",
}

UF_ALVO = "PR"

CNPJ_RE = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")


def normalizar_texto(valor: str) -> str:
    """Minúsculas, sem acento, com underscores no lugar de pontuação."""
    if not valor:
        return ""
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFKD", str(valor)) if not unicodedata.combining(c)
    )
    return re.sub(r"[^a-z0-9]+", "_", sem_acento.lower()).strip("_")


def normalizar_cnpj(valor: str) -> str:
    """Devolve só os 14 dígitos do CNPJ (ou string vazia)."""
    return re.sub(r"\D", "", str(valor or ""))[:14]


def formatar_cnpj(cnpj: str) -> str:
    digitos = normalizar_cnpj(cnpj)
    if len(digitos) != 14:
        return digitos
    return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:12]}-{digitos[12:]}"


def _digito_verificador(base: str, pesos: Sequence[int]) -> int:
    soma = sum(int(digito) * peso for digito, peso in zip(base, pesos))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def cnpj_valido(valor: str) -> bool:
    """Valida os dois dígitos verificadores do CNPJ."""
    cnpj = normalizar_cnpj(valor)
    if len(cnpj) != 14 or len(set(cnpj)) == 1:
        return False
    pesos_1 = (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
    pesos_2 = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
    if _digito_verificador(cnpj[:12], pesos_1) != int(cnpj[12]):
        return False
    return _digito_verificador(cnpj[:13], pesos_2) == int(cnpj[13])


def normalizar_cnae(valor: str | int) -> str:
    return re.sub(r"\D", "", str(valor or ""))[:7]


def cnae_elegivel(cnae_principal: str | int, cnaes_secundarios: Iterable[str | int] = ()) -> bool:
    """True se o CNAE principal ou algum secundário estiver na lista alvo."""
    if normalizar_cnae(cnae_principal) in CNAES_ALVO:
        return True
    return any(normalizar_cnae(cnae) in CNAES_ALVO for cnae in cnaes_secundarios)


def uf_elegivel(uf: str, alvo: str = UF_ALVO) -> bool:
    return str(uf or "").strip().upper() == alvo.upper()


def extrair_cnpj(texto: str) -> str | None:
    """Acha o primeiro CNPJ válido dentro de um texto."""
    for candidato in CNPJ_RE.findall(str(texto or "")):
        if cnpj_valido(candidato):
            return formatar_cnpj(candidato)
    return None


def detectar_coluna(cabecalho: Sequence[str], candidatos: Sequence[str]) -> str | None:
    """Compara cabeçalhos normalizados com uma lista de nomes prováveis."""
    mapa = {normalizar_texto(coluna): coluna for coluna in cabecalho}
    for candidato in candidatos:
        chave = normalizar_texto(candidato)
        if chave in mapa:
            return mapa[chave]
    for candidato in candidatos:
        chave = normalizar_texto(candidato)
        for normalizado, original in mapa.items():
            if len(chave) >= 4 and chave in normalizado:
                return original
    return None


def coluna_uf_por_valores(
    linhas: Sequence[dict[str, str]], cabecalho: Sequence[str], limite: int = 50
) -> str | None:
    """Fallback: escolhe a coluna cujos valores mais parecem UF (2 letras)."""
    melhor: tuple[float, str] | None = None
    amostra = linhas[:limite]
    if not amostra:
        return None
    for coluna in cabecalho:
        valores = [str(linha.get(coluna, "")).strip() for linha in amostra]
        valores = [valor for valor in valores if valor]
        if not valores:
            continue
        proporcao = sum(1 for valor in valores if re.fullmatch(r"[A-Za-z]{2}", valor)) / len(valores)
        if proporcao >= 0.8 and (melhor is None or proporcao > melhor[0]):
            melhor = (proporcao, coluna)
    return melhor[1] if melhor else None


def slug(valor: str, limite: int = 60) -> str:
    texto = normalizar_texto(valor).replace("_", "-").strip("-")
    return (texto or "empresa")[:limite].strip("-")


def hoje_iso() -> str:
    return date.today().isoformat()


def juntar_telefone(*partes: str | None) -> str:
    limpas = [str(parte).strip() for parte in partes if str(parte or "").strip()]
    return " ".join(limpas)
