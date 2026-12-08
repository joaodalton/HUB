#!/usr/bin/env python3
"""Enriquece uma planilha de prospectos com dados públicos de CNPJ.

Fonte: BrasilAPI (https://brasilapi.com.br), que espelha a base pública da
Receita Federal. Não usa chave de API. Consulta uma empresa por vez, com
cache local e pausa entre chamadas.

O que este script NÃO faz:
- não busca sócios (QSA) nem qualquer dado pessoal;
- não raspa LinkedIn;
- não envia mensagem para ninguém.

Uso:
    python enriquecer_cnpj.py --input prospectos.csv
    python enriquecer_cnpj.py --input prospectos.csv --somente-elegiveis
    python enriquecer_cnpj.py --input prospectos.csv --limite 5 --sleep 1

Saída padrão: prospectos_enriquecidos.csv, ao lado da entrada.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from comum import (
    CNAES_ALVO,
    UF_ALVO,
    cnae_elegivel,
    formatar_cnpj,
    hoje_iso,
    juntar_telefone,
    normalizar_cnae,
    normalizar_cnpj,
    cnpj_valido,
    uf_elegivel,
)

API = "https://brasilapi.com.br/api/cnpj/v1/{cnpj}"

CAMPOS_NOVOS = [
    "razao_social",
    "nome_fantasia",
    "municipio",
    "uf",
    "cnae_principal",
    "cnae_descricao",
    "cnae_secundarios",
    "porte",
    "capital_social",
    "situacao_cadastral",
    "data_inicio_atividade",
    "telefone",
    "email_publico",
    "elegivel",
    "fonte_dados",
    "consultado_em",
    "erro_enriquecimento",
]


def consultar_api(cnpj: str, timeout: int = 20, tentativas: int = 3) -> dict[str, Any] | None:
    """Consulta a BrasilAPI. Devolve None para 404; levanta erro nos demais casos."""
    url = API.format(cnpj=cnpj)
    requisicao = urllib.request.Request(
        url,
        headers={
            "User-Agent": "HUB-prospeccao/1.0 (contato via landing do HUB)",
            "Accept": "application/json",
        },
    )
    for tentativa in range(1, tentativas + 1):
        try:
            with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
                return json.loads(resposta.read().decode("utf-8"))
        except urllib.error.HTTPError as erro:
            if erro.code == 404:
                return None
            if erro.code in (429, 500, 502, 503, 504) and tentativa < tentativas:
                time.sleep(2 * tentativa)
                continue
            raise RuntimeError(f"HTTP {erro.code} ao consultar {cnpj}") from erro
        except urllib.error.URLError as erro:
            if tentativa < tentativas:
                time.sleep(2 * tentativa)
                continue
            raise RuntimeError(f"falha de rede em {cnpj}: {erro.reason}") from erro
    return None


def _cnaes_secundarios(dados: dict[str, Any]) -> list[str]:
    brutos = dados.get("cnaes_secundarios") or []
    codigos: list[str] = []
    for item in brutos:
        if isinstance(item, dict):
            codigo = item.get("codigo") or item.get("cnae") or ""
        else:
            codigo = item
        normalizado = normalizar_cnae(codigo)
        if normalizado:
            codigos.append(normalizado)
    return codigos


def normalizar_resposta(dados: dict[str, Any], uf_alvo: str = UF_ALVO) -> dict[str, str]:
    """Converte a resposta da API nas colunas da planilha.

    Ignora deliberadamente o campo `qsa` (sócios), que é dado pessoal e não
    é necessário para qualificar a empresa.
    """
    cnae_principal = normalizar_cnae(dados.get("cnae_fiscal") or "")
    secundarios = _cnaes_secundarios(dados)
    uf = str(dados.get("uf") or "").strip().upper()
    elegivel = uf_elegivel(uf, uf_alvo) and cnae_elegivel(cnae_principal, secundarios)
    return {
        "razao_social": str(dados.get("razao_social") or "").strip(),
        "nome_fantasia": str(dados.get("nome_fantasia") or "").strip(),
        "municipio": str(dados.get("municipio") or "").strip(),
        "uf": uf,
        "cnae_principal": cnae_principal,
        "cnae_descricao": str(dados.get("cnae_fiscal_descricao") or "").strip(),
        "cnae_secundarios": ";".join(secundarios),
        "porte": str(dados.get("porte") or "").strip(),
        "capital_social": str(dados.get("capital_social") or "").strip(),
        "situacao_cadastral": str(dados.get("descricao_situacao_cadastral") or "").strip(),
        "data_inicio_atividade": str(dados.get("data_inicio_atividade") or "").strip(),
        "telefone": juntar_telefone(dados.get("ddd_telefone_1"), dados.get("telefone_1")),
        "email_publico": str(dados.get("email") or "").strip().lower(),
        "elegivel": "sim" if elegivel else "nao",
        "fonte_dados": "BrasilAPI/Receita Federal",
        "consultado_em": hoje_iso(),
        "erro_enriquecimento": "",
    }


def carregar_cache(caminho: Path) -> dict[str, dict[str, str]]:
    if not caminho.exists():
        return {}
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print(f"aviso: cache ilegível em {caminho}; ignorando", file=sys.stderr)
        return {}


def salvar_cache(caminho: Path, cache: dict[str, dict[str, str]]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def _detectar_dialeto(amostra: str) -> csv.Dialect:
    try:
        return csv.Sniffer().sniff(amostra, delimiters=",;\t|")
    except csv.Error:
        return csv.excel


def enriquecer(
    entrada: Path,
    saida: Path,
    cache_path: Path,
    uf_alvo: str,
    sleep: float,
    limite: int,
    somente_elegiveis: bool,
    timeout: int,
) -> dict[str, int]:
    with entrada.open("r", encoding="utf-8-sig", newline="") as arquivo:
        amostra = arquivo.read(8192)
        arquivo.seek(0)
        leitor = csv.DictReader(arquivo, dialect=_detectar_dialeto(amostra))
        if not leitor.fieldnames:
            raise SystemExit("entrada sem cabeçalho")
        campos = [campo.strip() for campo in leitor.fieldnames]
        for campo in CAMPOS_NOVOS:
            if campo not in campos:
                campos.append(campo)
        linhas = [
            {str(chave).strip(): (valor or "").strip() for chave, valor in linha.items()}
            for linha in leitor
        ]

    cache = carregar_cache(cache_path)
    estatisticas = {"total": len(linhas), "cache": 0, "api": 0, "erros": 0, "elegiveis": 0}
    saida_linhas: list[dict[str, str]] = []

    for indice, linha in enumerate(linhas, start=1):
        if limite and indice > limite:
            break
        cnpj = normalizar_cnpj(linha.get("cnpj", ""))
        if not cnpj_valido(cnpj):
            linha["erro_enriquecimento"] = "CNPJ ausente ou inválido"
            linha["elegivel"] = "nao"
            estatisticas["erros"] += 1
            saida_linhas.append(linha)
            continue

        enriquecido = cache.get(cnpj)
        if enriquecido is None:
            try:
                resposta = consultar_api(cnpj, timeout=timeout)
                if resposta is None:
                    linha["erro_enriquecimento"] = "CNPJ não encontrado na base pública"
                    linha["elegivel"] = "nao"
                    estatisticas["erros"] += 1
                    saida_linhas.append(linha)
                    continue
                enriquecido = normalizar_resposta(resposta, uf_alvo)
                cache[cnpj] = enriquecido
                estatisticas["api"] += 1
                time.sleep(sleep)
                if estatisticas["api"] % 20 == 0:
                    salvar_cache(cache_path, cache)
            except RuntimeError as erro:
                linha["erro_enriquecimento"] = str(erro)
                linha["elegivel"] = "nao"
                estatisticas["erros"] += 1
                saida_linhas.append(linha)
                continue
        else:
            estatisticas["cache"] += 1

        linha.update(enriquecido)
        linha["cnpj"] = formatar_cnpj(cnpj)
        if enriquecido.get("elegivel") == "sim":
            estatisticas["elegiveis"] += 1
        if somente_elegiveis and enriquecido.get("elegivel") != "sim":
            continue
        saida_linhas.append(linha)

    if "cnpj" in campos:
        campos.remove("cnpj")
        campos.insert(0, "cnpj")

    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(
            arquivo, fieldnames=campos, extrasaction="ignore", delimiter=";", lineterminator="\n"
        )
        escritor.writeheader()
        for linha in saida_linhas:
            escritor.writerow({campo: linha.get(campo, "") for campo in campos})

    salvar_cache(cache_path, cache)
    return estatisticas


def main() -> None:
    parser = argparse.ArgumentParser(description="Enriquece prospectos com dados públicos de CNPJ.")
    parser.add_argument("--input", required=True, type=Path, help="CSV de entrada (precisa de coluna cnpj)")
    parser.add_argument("--output", type=Path, help="CSV de saída (padrão: <entrada>_enriquecido.csv)")
    parser.add_argument("--cache", type=Path, help="JSON de cache (padrão: .cache_cnpj.json ao lado da saída)")
    parser.add_argument("--uf", default=UF_ALVO, help="UF alvo para marcar elegível (padrão: PR)")
    parser.add_argument("--sleep", type=float, default=0.5, help="pausa entre consultas reais (segundos)")
    parser.add_argument("--limite", type=int, default=0, help="processa só as N primeiras linhas (0 = todas)")
    parser.add_argument("--somente-elegiveis", action="store_true", help="grava apenas linhas elegíveis")
    parser.add_argument("--timeout", type=int, default=20, help="timeout por requisição (segundos)")
    args = parser.parse_args()

    saida = args.output or args.input.with_name(f"{args.input.stem}_enriquecido.csv")
    cache = args.cache or saida.with_name(".cache_cnpj.json")

    estatisticas = enriquecer(
        entrada=args.input,
        saida=saida,
        cache_path=cache,
        uf_alvo=args.uf,
        sleep=args.sleep,
        limite=args.limite,
        somente_elegiveis=args.somente_elegiveis,
        timeout=args.timeout,
    )
    print(
        f"total={estatisticas['total']} "
        f"api={estatisticas['api']} cache={estatisticas['cache']} "
        f"erros={estatisticas['erros']} elegiveis={estatisticas['elegiveis']}"
    )
    print(f"saída: {saida}")
    print(f"cache: {cache}")


if __name__ == "__main__":
    main()
