# (b) Abordagem — LinkedIn e e-mail

Objetivo: transformar a lista qualificada em **conversas**, não em disparos.
O ativo aqui é a personalização; o volume é consequência, não meta.

## O que este pacote faz e não faz

- **Faz:** gera rascunhos por empresa a partir da planilha, com nome do
  decisor, cidade, dor provável e assinatura.
- **Não faz:** não envia, não conecta, não raspa LinkedIn, não automatiza
  convite nem mensagem.

Automação de convite/DM no LinkedIn viola o contrato da plataforma e o
risco é a conta ser restringida. Para um SaaS de ticket alto com dezenas
de contas no Paraná, o volume não justifica o risco.

## Cadência

| Dia | Canal | O que vai |
|---|---|---|
| D0 | LinkedIn | Convite com nota curta (`linkedin_nota`) |
| D0 | E-mail | Primeiro contato (`email_1`) — só se você tem o e-mail |
| D+3 | LinkedIn | Follow-up após aceitar (`linkedin_1`) |
| D+4 | E-mail | Follow-up curto (`email_2`) |
| D+10 | LinkedIn | Pergunta única, sem call (`linkedin_2`) |
| D+11 | E-mail | Fecha o loop com dignidade (`email_3`) |
| D+14 | — | Marca `descartado` ou `nutrição` e para |

Regra: **um toque por dia por empresa, no máximo**. Se a pessoa responder,
saia da cadência e responda como humano.

## Como gerar

1. Copie o perfil e preencha seus dados:

   ```powershell
   Copy-Item perfil.example.json perfil.json
   ```

2. Rode o gerador (depois de enriquecer a planilha no passo a):

   ```powershell
   python gerar_abordagens.py
   ```

3. Abra `abordagens/<empresa>/`, leia a `ficha.md`, ajuste o que for
   específico e envie manualmente.

Saída por empresa:

```
abordagens/solar-parana/
├── linkedin_nota.txt   # convite, até 300 caracteres
├── linkedin_1.txt      # após aceitar
├── linkedin_2.txt      # D+10
├── email_1.txt         # D0 (a primeira linha é o Assunto)
├── email_2.txt         # D+4
├── email_3.txt         # D+11
└── ficha.md            # dados, links e checklist
```

O `resumo.csv` lista todas as empresas geradas e os avisos (sem e-mail,
sem LinkedIn, nota longa, etc.).

## Personalização que importa

Antes de enviar, troque **uma** frase por algo que só se aplica àquela
empresa. Exemplos:

- "Vi que vocês têm usina em [município] e atendem [região]."
- "Vocês entraram no GD II em [ano], certo?"
- "O [nome] comentou no [evento] que o rateio estava travando."

Se você não consegue escrever essa frase, a empresa ainda não está
qualificada. Não mande genérico.

## LinkedIn — regras práticas

- Máximo **20 convites/dia** e **20 mensagens/dia**. Menos é mais.
- Não coloque link no primeiro contato. Link no convite derruba aceite.
- Nota de conexão: até **300 caracteres**, sem pitch de produto.
- Depois do aceite, espere algumas horas antes do follow-up.
- Não use "automação", "escala", "transformação digital". Fale de rateio,
  UC sem usina, documento faltando, boleto.
- Se a pessoa não responde em 14 dias, pare. Insistir queima a marca.

## E-mail — regras práticas

- Texto puro, sem imagem, sem template colorido, sem anexo.
- Um CTA por e-mail. O CTA é uma resposta ("pode", "manda"), não um link.
- Assunto curto e específico. Nada de "Oportunidade imperdível".
- Identifique-se e ofereça saída em todo e-mail.
- Se possível, use um domínio próprio (não `@gmail.com`) e configure SPF,
  DKIM e DMARC. Sem isso, o e-mail cai em spam.
- Não compre lista. Não dispare para 500 de uma vez.

## Métricas para acompanhar

| Etapa | Meta inicial |
|---|---|
| Convites aceitos | 30–40% |
| Respostas (LinkedIn + e-mail) | 10–15% |
| Diagnósticos agendados | 5–8 por 100 contatos |
| Testes iniciados | 2–3 por 100 contatos |
| Fechamentos | 1–2 por 100 contatos |

Se os aceites estão altos e as respostas baixas, o problema é a mensagem.
Se os aceites estão baixos, o problema é o perfil ou o alvo.

## LGPD e reputação

- Use apenas dados profissionais públicos (LinkedIn, site, CNPJ).
- Diga quem você é e por que está escrevendo.
- Ofereça remoção em todo contato e cumpra imediatamente.
- Guarde a planilha fora do git (o `.gitignore` de `vendas/` já cobre).
- Se alguém pedir para não ser contatado, marque `nao_contatar` e pare.

## O que não vender

O `VISAO.md` trata os robôs de concessionária (V6.0) como futuro, sem
prazo. Não venda "robô que lê AVA", "robô que envia rateio" ou "robô que
verifica protocolo" como se estivessem prontos. Venda o que existe hoje:
cadastro, pendências automáticas, rateio semi-automático com formulário
Copel, documentos, ASAAS e comunicação.

Objeções e respostas estão em `../../venda.md`, seção 8.
