#!/usr/bin/env python3
"""Gera rascunhos de abordagem (LinkedIn e e-mail) a partir da planilha.

Não envia nada. Não abre navegador. Só escreve arquivos de texto em
`abordagens/<empresa>/`, um por canal, para você revisar e enviar à mão.

Uso:
    python gerar_abordagens.py
    python gerar_abordagens.py --input ..\\01-prospeccao\\prospectos_enriquecidos.csv
    python gerar_abordagens.py --limite 5
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parent / "01-prospeccao"))

from comum import detectar_coluna, normalizar_texto, slug  # noqa: E402

PLACEHOLDER = re.compile(r"{{\s*([a-zA-Z0-9_]+)\s*}}")
STATUS_IGNORADOS = {"descartado", "cliente", "perdido", "nao_contatar", "não_contatar"}

PERFIL_PADRAO: dict[str, str] = {
    "seu_nome": "[SEU_NOME]",
    "seu_cargo": "[SEU_CARGO]",
    "seu_whatsapp": "[SEU_WHATSAPP]",
    "seu_email": "[SEU_EMAIL]",
    "link_diagnostico": "[LINK_DO_DIAGNOSTICO]",
}


def _detectar_dialeto(amostra: str) -> csv.Dialect:
    try:
        return csv.Sniffer().sniff(amostra, delimiters=",;\t|")
    except csv.Error:
        return csv.excel


def ler_planilha(caminho: Path) -> list[dict[str, str]]:
    with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
        amostra = arquivo.read(8192)
        arquivo.seek(0)
        leitor = csv.DictReader(arquivo, dialect=_detectar_dialeto(amostra))
        if not leitor.fieldnames:
            raise SystemExit(f"{caminho} não tem cabeçalho legível")
        return [
            {str(chave).strip(): (valor or "").strip() for chave, valor in linha.items()}
            for linha in leitor
        ]


def carregar_perfil(caminho: Path) -> tuple[dict[str, str], list[str]]:
    if not caminho.exists():
        return dict(PERFIL_PADRAO), [f"perfil não encontrado em {caminho}"]
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        return dict(PERFIL_PADRAO), [f"perfil inválido: {erro}"]
    perfil = dict(PERFIL_PADRAO)
    perfil.update({chave: str(valor) for chave, valor in dados.items() if valor is not None})
    return perfil, []


def _numero(valor: str) -> int:
    digitos = re.sub(r"\D", "", str(valor or ""))
    return int(digitos) if digitos else 0


def variaveis_da_linha(linha: dict[str, str], perfil: dict[str, str]) -> dict[str, str]:
    decisor = linha.get("decisor_nome", "").strip()
    primeiro_nome = decisor.split()[0] if decisor else ""
    saudacao = f"Oi, {primeiro_nome}," if primeiro_nome else "Olá,"
    empresa = (linha.get("nome_fantasia") or linha.get("razao_social") or "sua operação").strip()
    municipio = linha.get("municipio", "").strip() or "no Paraná"
    faz_rateio = linha.get("faz_rateio", "").strip().lower()
    ucs = _numero(linha.get("ucs_estimadas", ""))

    if faz_rateio in {"sim", "s", "true", "1"}:
        dor = "rateio e cobrança"
    elif ucs >= 50:
        dor = "volume de UCs e documentos"
    else:
        dor = "organização de clientes, UCs e documentos"

    variaveis = {
        "saudacao": saudacao,
        "primeiro_nome": primeiro_nome,
        "empresa": empresa,
        "municipio": municipio,
        "dor": dor,
        "prova": "O HUB organiza clientes, UCs, usinas, rateio e cobrança em um painel só.",
    }
    variaveis.update(perfil)
    return variaveis


def renderizar(texto: str, variaveis: dict[str, str]) -> tuple[str, list[str]]:
    faltantes = sorted(set(PLACEHOLDER.findall(texto)) - set(variaveis))
    renderizado = PLACEHOLDER.sub(lambda m: str(variaveis.get(m.group(1), m.group(0))), texto)
    return renderizado, faltantes


def ficha(linha: dict[str, str], avisos: list[str]) -> str:
    def campo(nome: str) -> str:
        return linha.get(nome, "").strip() or "—"

    linhas = [
        f"# {campo('nome_fantasia') if linha.get('nome_fantasia') else campo('razao_social')}",
        "",
        f"- **CNPJ:** {campo('cnpj')}",
        f"- **Cidade:** {campo('municipio')} / {campo('uf')}",
        f"- **CNAE:** {campo('cnae_principal')} — {campo('cnae_descricao')}",
        f"- **Porte:** {campo('porte')}",
        f"- **Usinas / UCs (estimativa):** {campo('usinas_estimadas')} / {campo('ucs_estimadas')}",
        f"- **Faz rateio:** {campo('faz_rateio')}",
        f"- **Decisor:** {campo('decisor_nome')} — {campo('decisor_cargo')}",
        f"- **LinkedIn:** {campo('linkedin')}",
        f"- **E-mail:** {campo('email')}",
        f"- **Telefone:** {campo('telefone')}",
        f"- **Fonte:** {campo('fonte')}",
        f"- **Status:** {campo('status')}",
        "",
        "## Antes de enviar",
        "",
        "- [ ] Confirmei que a empresa opera GD e atende na área Copel.",
        "- [ ] Confirmei o nome e o cargo do decisor.",
        "- [ ] Troquei a frase de contexto por algo específico da empresa.",
        "- [ ] O e-mail tem opt-out e identificação.",
        "- [ ] Não estou enviando no automático nem em massa.",
    ]
    if avisos:
        linhas.extend(["", "## Avisos do gerador", ""])
        linhas.extend(f"- {aviso}" for aviso in avisos)
    return "\n".join(linhas) + "\n"


def gerar(
    entrada: Path,
    saida: Path,
    perfil_path: Path,
    templates_dir: Path,
    limite: int,
) -> dict[str, int]:
    linhas = ler_planilha(entrada)
    perfil, avisos_perfil = carregar_perfil(perfil_path)
    templates = {
        caminho.stem: caminho.read_text(encoding="utf-8")
        for caminho in sorted(templates_dir.glob("*.txt"))
    }
    if not templates:
        raise SystemExit(f"nenhum template .txt em {templates_dir}")

    estatisticas = {"geradas": 0, "ignoradas": 0, "avisos": 0}
    resumo: list[dict[str, str]] = []

    for indice, linha in enumerate(linhas, start=1):
        if limite and indice > limite:
            break
        status = normalizar_texto(linha.get("status", ""))
        if status in STATUS_IGNORADOS:
            estatisticas["ignoradas"] += 1
            continue

        variaveis = variaveis_da_linha(linha, perfil)
        avisos = list(avisos_perfil)
        if not linha.get("email"):
            avisos.append("sem e-mail na planilha: o e-mail não será útil")
        if not linha.get("linkedin"):
            avisos.append("sem LinkedIn na planilha: use o e-mail ou ache o perfil manualmente")
        if not linha.get("decisor_nome"):
            avisos.append("sem nome do decisor: a saudação sai genérica")

        pasta = saida / slug(variaveis["empresa"])
        pasta.mkdir(parents=True, exist_ok=True)

        for nome, template in templates.items():
            texto, faltantes = renderizar(template, variaveis)
            if faltantes:
                avisos.append(f"{nome}: variáveis sem valor: {', '.join(faltantes)}")
            if nome.startswith("linkedin") and len(texto) > 300:
                avisos.append(f"{nome}: {len(texto)} caracteres (limite de nota de conexão: 300)")
            (pasta / f"{nome}.txt").write_text(texto, encoding="utf-8")

        (pasta / "ficha.md").write_text(ficha(linha, avisos), encoding="utf-8")
        estatisticas["geradas"] += 1
        estatisticas["avisos"] += len(avisos)
        resumo.append(
            {
                "empresa": variaveis["empresa"],
                "decisor": linha.get("decisor_nome", ""),
                "email": linha.get("email", ""),
                "linkedin": linha.get("linkedin", ""),
                "status": linha.get("status", ""),
                "pasta": str(pasta),
                "avisos": " | ".join(avisos),
            }
        )

    saida.mkdir(parents=True, exist_ok=True)
    campos = ["empresa", "decisor", "email", "linkedin", "status", "pasta", "avisos"]
    with (saida / "resumo.csv").open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";", lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(resumo)
    return estatisticas


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera rascunhos de abordagem por empresa.")
    parser.add_argument(
        "--input",
        type=Path,
        default=RAIZ.parent / "01-prospeccao" / "prospectos_enriquecidos.csv",
        help="planilha enriquecida (padrão: 01-prospeccao/prospectos_enriquecidos.csv)",
    )
    parser.add_argument("--output", type=Path, default=RAIZ / "abordagens")
    parser.add_argument("--perfil", type=Path, default=RAIZ / "perfil.json")
    parser.add_argument("--templates", type=Path, default=RAIZ / "templates")
    parser.add_argument("--limite", type=int, default=0)
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(
            f"planilha não encontrada: {args.input}\n"
            "Rode primeiro o enriquecimento em 01-prospeccao/ ou passe --input."
        )
    if not args.perfil.exists():
        print(
            f"aviso: crie {args.perfil} a partir de perfil.example.json; "
            "sem ele, os campos de assinatura saem como [PLACEHOLDER].",
            file=sys.stderr,
        )

    estatisticas = gerar(args.input, args.output, args.perfil, args.templates, args.limite)
    print(
        f"geradas={estatisticas['geradas']} ignoradas={estatisticas['ignoradas']} "
        f"avisos={estatisticas['avisos']}"
    )
    print(f"saída: {args.output}")


if __name__ == "__main__":
    main()
