#!/usr/bin/env python3
"""Normaliza uma exportação da ANEEL (SIGA ou cadastro de GD) para prospecção.

A ANEEL publica os dados em CSV/XLSX com nomes de coluna que mudam entre
exportações. Este script não depende de um layout fixo: detecta as colunas
de UF, nome, município, potência e CNPJ a partir do cabeçalho e dos valores.

Uso:
    python importar_aneel.py --input siga.csv --output aneel_pr.csv
    python importar_aneel.py --input gd.csv --uf PR --uf-col UF

Saída: cnpj,nome,municipio,uf,potencia_kw,fonte,observacao

Se a exportação não tiver CNPJ, a coluna sai vazia e `observacao` explica.
Nesse caso, enriqueça por nome/CNPJ manualmente antes de rodar
`enriquecer_cnpj.py`.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path
from typing import Sequence

from comum import (
    detectar_coluna,
    coluna_uf_por_valores,
    extrair_cnpj,
    normalizar_texto,
)

CANDIDATOS_UF = ["uf", "sigla_uf", "uf_empreendimento", "uf_titular", "estado", "uf_geracao"]
CANDIDATOS_NOME = [
    "nome",
    "empreendimento",
    "nome_empreendimento",
    "titular",
    "nome_titular",
    "razao_social",
    "usina",
    "nome_usina",
]
CANDIDATOS_MUNICIPIO = ["municipio", "municipio_empreendimento", "cidade", "municipio_titular"]
CANDIDATOS_POTENCIA = [
    "potencia",
    "potencia_kw",
    "potencia_instalada",
    "potencia_outorgada_kw",
    "capacidade_kw",
    "potencia_fiscalizada_kw",
]


def _detectar_dialeto(amostra: str) -> csv.Dialect:
    try:
        return csv.Sniffer().sniff(amostra, delimiters=",;\t|")
    except csv.Error:
        return csv.excel


def _ler_linhas(caminho: Path) -> tuple[list[str], list[dict[str, str]]]:
    with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
        amostra = arquivo.read(8192)
        arquivo.seek(0)
        dialeto = _detectar_dialeto(amostra)
        leitor = csv.DictReader(arquivo, dialect=dialeto)
        if not leitor.fieldnames:
            raise SystemExit(f"{caminho} não tem cabeçalho legível")
        cabecalho = [coluna.strip() for coluna in leitor.fieldnames]
        linhas = [{chave.strip(): (valor or "").strip() for chave, valor in linha.items()} for linha in leitor]
    return cabecalho, linhas


def _numero(valor: str) -> str:
    texto = str(valor or "").strip().replace(" ", "")
    if not texto:
        return ""
    # 1.234,56 -> 1234.56 | 1234.56 -> 1234.56
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        return f"{float(texto):.2f}"
    except ValueError:
        return texto


def _cnpj_da_linha(linha: dict[str, str], coluna_nome: str | None) -> str | None:
    if coluna_nome:
        achado = extrair_cnpj(linha.get(coluna_nome, ""))
        if achado:
            return achado
    for valor in linha.values():
        achado = extrair_cnpj(valor)
        if achado:
            return achado
    return None


def processar(
    caminho: Path,
    uf_alvo: str = "PR",
    uf_col: str | None = None,
    nome_col: str | None = None,
    municipio_col: str | None = None,
    potencia_col: str | None = None,
    fonte: str = "ANEEL",
) -> list[dict[str, str]]:
    cabecalho, linhas = _ler_linhas(caminho)
    if not linhas:
        return []

    coluna_uf = uf_col or detectar_coluna(cabecalho, CANDIDATOS_UF) or coluna_uf_por_valores(linhas, cabecalho)
    if not coluna_uf:
        raise SystemExit(
            "não encontrei a coluna de UF. Rode com --uf-col NOME_DA_COLUNA "
            f"(cabeçalho: {', '.join(cabecalho)})"
        )
    coluna_nome = nome_col or detectar_coluna(cabecalho, CANDIDATOS_NOME)
    coluna_municipio = municipio_col or detectar_coluna(cabecalho, CANDIDATOS_MUNICIPIO)
    coluna_potencia = potencia_col or detectar_coluna(cabecalho, CANDIDATOS_POTENCIA)

    registros: list[dict[str, str]] = []
    for linha in linhas:
        uf = str(linha.get(coluna_uf, "")).strip().upper()
        if uf != uf_alvo.upper():
            continue
        nome = str(linha.get(coluna_nome, "")).strip() if coluna_nome else ""
        municipio = str(linha.get(coluna_municipio, "")).strip() if coluna_municipio else ""
        cnpj = _cnpj_da_linha(linha, coluna_nome)
        potencia = _numero(linha.get(coluna_potencia, "")) if coluna_potencia else ""
        registros.append(
            {
                "cnpj": cnpj or "",
                "nome": nome,
                "municipio": municipio,
                "uf": uf,
                "potencia_kw": potencia,
                "fonte": fonte,
                "observacao": "" if cnpj else "CNPJ não encontrado na exportação",
            }
        )

    # Deduplica por CNPJ; sem CNPJ, por nome + município. Mantém a maior potência.
    consolidado: dict[str, dict[str, str]] = {}
    for registro in registros:
        chave = registro["cnpj"] or f"{normalizar_texto(registro['nome'])}|{normalizar_texto(registro['municipio'])}"
        atual = consolidado.get(chave)
        if atual is None:
            consolidado[chave] = registro
            continue
        try:
            if float(registro["potencia_kw"] or 0) > float(atual["potencia_kw"] or 0):
                consolidado[chave] = registro
        except ValueError:
            pass
    return list(consolidado.values())


def main() -> None:
    parser = argparse.ArgumentParser(description="Filtra e normaliza uma exportação da ANEEL para o Paraná.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", type=Path, help="CSV de saída (padrão: aneel_pr.csv)")
    parser.add_argument("--uf", default="PR")
    parser.add_argument("--uf-col", help="força o nome da coluna de UF")
    parser.add_argument("--nome-col", help="força o nome da coluna de nome/empreendimento")
    parser.add_argument("--municipio-col", help="força o nome da coluna de município")
    parser.add_argument("--potencia-col", help="força o nome da coluna de potência")
    parser.add_argument("--fonte", default="ANEEL")
    args = parser.parse_args()

    saida = args.output or Path("aneel_pr.csv")
    registros = processar(
        args.input,
        uf_alvo=args.uf,
        uf_col=args.uf_col,
        nome_col=args.nome_col,
        municipio_col=args.municipio_col,
        potencia_col=args.potencia_col,
        fonte=args.fonte,
    )

    campos = ["cnpj", "nome", "municipio", "uf", "potencia_kw", "fonte", "observacao"]
    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";", lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(registros)

    com_cnpj = sum(1 for registro in registros if registro["cnpj"])
    print(f"linhas={len(registros)} com_cnpj={com_cnpj} sem_cnpj={len(registros) - com_cnpj}")
    print(f"saída: {saida}")
    if com_cnpj < len(registros):
        print(
            "aviso: parte das linhas não tem CNPJ. Ajuste com --nome-col/--uf-col "
            "ou complete manualmente antes de enriquecer.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
