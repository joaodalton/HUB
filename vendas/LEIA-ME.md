# Vendas — kit de campo do HUB

Três pastas, na ordem em que você usa. Nada aqui envia mensagem, raspa LinkedIn
ou toca em produção sozinho.

| # | Pasta | Entrega | Comece por |
|---|---|---|---|
| a | `01-prospeccao/` | Planilha de prospectos + enriquecimento por CNPJ (BrasilAPI) + normalizador de exportação da ANEEL | `01-prospeccao/LEIA-ME.md` |
| b | `02-abordagem/` | Gerador de rascunhos de LinkedIn e e-mail + roteiro de diagnóstico de 20 min | `02-abordagem/LEIA-ME.md` |
| c | `03-landing/` | Seção "Copel · Paraná" pronta para colar na landing, com CTA de diagnóstico | `03-landing/LEIA-ME.md` |

## A sequência

1. **Monte a lista** (`01`). Universo do Paraná é de dezenas de operações, não
   de milhares. Qualifique antes de abordar.
2. **Gere os rascunhos** (`02`) a partir da planilha enriquecida. Revise,
   personalize uma frase por empresa e envie à mão.
3. **Publique a seção** (`03`) — **já está em `HUB\landing\index.html`** desde
   16/11/2026, entre `#comparativo` e `<!-- EM BREVE -->`. O passo a passo de
   inserção em `03-landing/LEIA-ME.md` fica como referência para editar depois.

## O que ainda não dá para vender como pronto

- Checkout e autoatendimento pós-pagamento: `SAAS_BILLING_READY=false`,
  V1.5-B pendente. Venda assistida com `criar_empresa.py` e convite.
- Robôs de concessionária (ler AVA, enviar rateio, verificar protocolo):
  V6.0, sem prazo. A landing já marca isso como "Em breve" — mantenha.

O discurso de venda, preço e objeções está em `../venda.md`.

## Dados e LGPD

`prospectos_enriquecidos.csv`, `aneel_pr.csv`, o cache de CNPJ e a pasta
`02-abordagem/abordagens/` estão no `.gitignore` desta pasta. Não comite
contato de pessoa física nem lista comprada. O enriquecimento ignora o QSA
(sócios) de propósito.
