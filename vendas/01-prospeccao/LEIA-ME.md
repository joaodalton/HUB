# (a) Prospecção — construir a lista do Paraná

Objetivo: sair de "empresas de energia" genéricas para uma lista curta de
operações de geração distribuída que atendem a Copel e têm dor operacional
real (rateio, UCs, documentos, cobrança).

## Arquivos

| Arquivo | Para quê |
|---|---|
| `prospectos.csv` | A planilha. Abra no Excel/LibreOffice. Apague a linha de exemplo. |
| `enriquecer_cnpj.py` | Preenche razão social, município, UF, CNAE, porte e situação a partir do CNPJ (BrasilAPI/Receita). |
| `importar_aneel.py` | Filtra uma exportação da ANEEL (SIGA ou GD) para o Paraná e extrai CNPJ quando existir. |
| `comum.py` | Funções compartilhadas (validação de CNPJ, CNAE, detecção de coluna). |
| `test_comum.py` | Testes dos parsers. Não bate na internet. |

## Ordem de uso

### 1. Monte o universo bruto

Não existe lista pronta. Combine, no mínimo, duas fontes:

- **ANEEL** — exportação do SIGA (usinas outorgadas) ou do cadastro de GD.
  Baixe o CSV e rode:

  ```powershell
  python importar_aneel.py --input siga.csv --output aneel_pr.csv
  ```

  O script detecta a coluna de UF, filtra `PR` e tenta extrair CNPJ do
  titular. Se o layout for diferente, force as colunas:

  ```powershell
  python importar_aneel.py --input siga.csv --uf-col UF --nome-col Titular --municipio-col Municipio
  ```

- **Copel – Geração Distribuída** — quem tem usina conectada na Copel é o
  ICP mais direto. Exporte/salve a lista e una com a da ANEEL.
- **ABGD e ABSOLAR** — associados com operação no Paraná.
- **Dados abertos de CNPJ (Receita)** — para achar empresas por CNAE e
  município. CNAEs úteis: `3511501` (geração), `3513100`
  (comercialização), `4321500` (instalação elétrica) e `7112000`
  (engenharia).
- **LinkedIn Sales Navigator** — local `Paraná, Brasil`, setor
  `Serviços de energia renovável`, 11–200 funcionários, palavras-chave
  `geração distribuída`, `energia por assinatura`, `usina solar`, `Copel`.
- **Indicação** — contabilidades de GD, integradores, advogados do setor.

### 2. Preencha o que só humano sabe

Na planilha, para cada empresa:

- `usinas_estimadas` e `ucs_estimadas` — estimativa serve; o diagnóstico
  corrige depois.
- `faz_rateio` — `sim` / `nao` / `nao_sei`. Sem rateio, o HUB resolve pouco.
- `decisor_nome`, `decisor_cargo`, `linkedin`, `email`, `telefone` —
  priorize sócio, diretor de operações ou responsável financeiro.
- `fonte` — de onde veio (ANEEL, Copel, ABGD, LinkedIn, indicação).
- `status` — `novo`, `qualificado`, `abordado`, `respondeu`,
  `diagnostico`, `teste`, `cliente`, `descartado`.

### 3. Enriqueça por CNPJ

```powershell
python enriquecer_cnpj.py --input prospectos.csv
```

Saída: `prospectos_enriquecidos.csv` (separado por `;`, compatível com
Excel pt-BR). O script:

- valida os dígitos do CNPJ antes de consultar;
- usa cache local (`.cache_cnpj.json`) para não repetir consulta;
- espera 0,5 s entre chamadas reais (ajuste com `--sleep`);
- marca `elegivel=sim` quando UF = PR **e** o CNAE principal ou secundário
  está na lista alvo;
- **não copia o QSA (sócios)** — dado pessoal que não é necessário para
  qualificar a empresa.

Para gravar só os elegíveis:

```powershell
python enriquecer_cnpj.py --input prospectos.csv --somente-elegiveis
```

### 4. Qualifique antes de abordar

Descarte sem dó quem:

- não faz rateio;
- tem uma usina só e poucas UCs;
- não atende na área Copel;
- é consultoria/instalador que não opera a assinatura.

O universo relevante no Paraná é de **dezenas**, não milhares. Melhor 40
empresas certas do que 400 aleatórias.

## Colunas da planilha

| Coluna | O que é |
|---|---|
| `cnpj` | 14 dígitos, com ou sem pontuação. |
| `razao_social` / `nome_fantasia` | Preenchidos pelo enriquecimento ou à mão. |
| `municipio` / `uf` | `uf` precisa ser `PR` para marcar elegível. |
| `cnae_principal` | 7 dígitos, sem pontuação. |
| `porte` | ME, EPP, DEMAS, etc. |
| `usinas_estimadas` / `ucs_estimadas` | Números inteiros. |
| `faz_rateio` | `sim`, `nao` ou `nao_sei`. |
| `decisor_*` / `linkedin` / `email` / `telefone` | Contato do decisor. |
| `fonte` | Origem do dado. |
| `status` | Estágio no funil. |
| `ultimo_contato` / `proximo_passo` | Cadência. |
| `observacoes` | Contexto que a abordagem deve citar. |

## LGPD, em uma página

- CNPJ, razão social, CNAE e endereço de empresa são **dados públicos**.
- Nome, cargo, e-mail e LinkedIn de uma pessoa são **dados pessoais**,
  mesmo em contexto B2B. Use o mínimo necessário, com base em legítimo
  interesse, e sempre ofereça saída ("responda remover").
- Não compre lista de contatos, não raspe LinkedIn, não use e-mail
  pessoal que você não usaria profissionalmente.
- O `.gitignore` de `vendas/` já impede que a planilha enriquecida e a
  pasta de abordagens entrem no repositório. Mantenha assim.

## Testes

```powershell
cd HUB\vendas\01-prospeccao
python -m unittest discover -s . -p "test_*.py" -v
```

Nenhum teste faz chamada de rede. A consulta real só acontece quando você
roda `enriquecer_cnpj.py` com um CNPJ válido.

## Limitações conhecidas

- A BrasilAPI pode ficar fora do ar ou limitar requisições; o script tenta
  3 vezes e registra o erro em `erro_enriquecimento`.
- `importar_aneel.py` depende do cabeçalho da exportação. Se a ANEEL mudar
  o layout, use os `--*-col` para apontar a coluna certa.
- O script não descobre o decisor. Essa é a parte humana (ou Sales
  Navigator) e é a que mais importa.
