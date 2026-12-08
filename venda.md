# HUB — Proposta de Venda

Documento de apoio à venda do sistema HUB para empresas de energia solar.
Público: operadoras de geração distribuída que trabalham com clientes, UCs,
usinas, documentos, rateio e cobrança.

> **Importante:** os valores de preço abaixo são *exemplo* para validar
> com o João antes de qualquer uso externo. A decisão oficial virá de
> `Documentos/md/product/VISAO.md` (seção 6) e do plano de preços
> `Documentos/md/product/2026-11-04-planos-assinatura-design.md`.

---

## 1. O problema

Empresas de energia solar operam vários tipos de dado espalhados:

- **Clientes**: CPF/CNPJ, contato, concessionária, status operacional;
- **UCs (unidades consumidoras)**: código ANEEL, consumo, base tarifária, ligação;
- **Usinas**: capacidade, inversores, percentual disponível para rateio;
- **Documentos**: termos de adesão, RG, contratos, faturas;
- **Rateio**: divisão de energia entre clientes (Copel e outras);
- **Cobrança**: boletos/faturas da concessionária e pagamentos dos clientes;
- **Comunicação**: WhatsApp e e-mail para agilizar o dia a dia.

Hoje isso é feito com planilhas, pastas do Google Drive dispersas e
processos manuais. O resultado: tempo perdido, risco de erro, dados
dificilmente auditáveis e cobrança imprecisa.

---

## 2. A solução

O **HUB** é uma plataforma única que centraliza tudo isso num painel
operacional diário, com:

- **Backlog operacional** automático: a cada abertura de tela, a lista de
  pendências (clientes sem UC, campos obrigatórios, documentos faltantes,
  UCs sem usina) já aponta o que precisa ser corrigido;
- **Cadastro completo** de clientes, UCs e usinas, com vínculo entre eles;
- **Rateio semi-automático**: cálculo por porcentagem, qualificação de
  usinas, geração do formulário oficial e emissão de PDF;
- **Gestão de documentos** com categorias e download em lote;
- **Cobrança via ASAAS**: geração de boleto/fatura, histórico e notificações
  de vencimento;
- **WhatsApp e e-mail** com templates por canal, conectados à plataforma.

---

## 3. Diferenciais que justificam comprar

1. **Reduz o trabalho manual** — o operador só trata o que a máquina
   aponta como pendente. Pendências são geradas sozinho (sem UC, campos
   faltando, documentos obrigatórios), e são resolvidas automaticamente
   quando o dado for corrigido.
2. **Privacidade e segurança embutida** — multi-tenant com isolamento por
   empresa em nível de banco. Dados de uma empresa nunca são visíveis
   para outra, mesmo digitando IDs.
3. **Documentos organizados** — categorização, filtro por cliente e download
   em lote, em vez de pastas do Drive sem lenho.
4. **Rateio de energia** — eleva o valor da operação: o operador vê quem
   está na fila, que usinas têm disponível, e como o rateio deve ser
   distribuído, com o formulário oficial pronto para submeter.
5. **Cobrança controlada** — geração de boleto via ASAAS, histórico e
   alertas de vencimento, conectados às pendências de cobrança.
6. **Comunicação automática** — WhatsApp e e-mail com templates padronizados
   e configuração por empresa, menos falhas de digitação.
7. **Orientação visual para o cliente** — cada tela mostra o estado do cliente
   (conectado a usinas, documentos ok, pendências abertas), o que ajuda a
   decidir a próxima ação e reduz contatos emergenciais.

---

## 4. Público-alvo

Empresas de energia solar (geração distribuída) que atualmente operam mais
de uma usina e possuem múltiplos clientes, e que queiram substituir planilhas
e pastas soltas por um sistema operacional centralizado.

Idealmente empresas que já gastam tempo com:
- organização de clientes/UCs/usinas;
- envio e acompanhamento de rateio;
- giro de faturas/boletos;
- mensagens para clientes sobre pagamentos, documentos ou pendências.

---

## 5. O que o sistema resolve na prática

| Dor do cliente | Como o HUB resolve |
|---|---|
| Não sabe o que está faltando para cada cliente | Pendências automáticas listam campo faltando, documento faltando, UC sem usina |
| Taxa de erro no rateio manual | Cálculo por porcentagem + formulário oficial + histórico por competência |
| Faturas espalhadas em PDFs | Importação em lote, cálculo de cobrança, histórico visual |
| Contato excessivo por e-mail/WhatsApp | Templates padronizados, exatamente um canal por situação |
| Não tem registro de quem editou o que | Auditoria de ação exposta na tela do cliente/UC/usina |
| Dados de cliente se misturam entre usinas | Isolamento multi-tenant e vínculo cliente ↔ UC ↔ usina no modelo |

---

## 6. Modelo de preço (exemplo — validar)

A decisão de preço é um ponto de negócio e deve ser validada com o João
antes de enviar para o cliente.

| Plano | Preço/mês | Usinas | UCs | Usuários | Funcionalidades |
|---|---|---|---|---|---|
| **Starter** | R$ 600 | 5 | 300 | 3 | Uso diário completo, rateio semi-automático, documentos, WhatsApp/email, ASAAS |
| **Avançado** | R$ 900 | 13 | 750 | 8 | Starter + leitura automática de AVA/boletos de concessionária |
| **Enterprise** | R$ 1200 | 19 | 1125 | 12 | Avançado + envio de rateio e verificação de protocolo por robô |
Regras de cobrança extras (exemplo):
- Usuario acima da franquia: R$ 3,50/unidade/mês;
- Usina acima da franquia: R$ 5,00/unidade/mês;
- UC acima da franquia: R$ 2,00/unidade/mês;
- Cliente: teto fixo de 1.000, sem custo adicional.

**Importante:** a **baixa** só pode ser feita com segurança depois que o
cliente tiver pago. O plano **teste** (secreto) dá 2 usinas / 50 UCs / 1
usuário por 14 dias sem cobrança, depois vira somente-leitura — útil para
provar o valor antes de comprar.

---

## 7. Prova de que o sistema não é só outro dashboard

- **Geração de dinheiro direta**: o rateio é calculado e o formulário oficial
  é emitido, redução de passos e de erro na submissão.
- **Cobrança testada no sandbox ASAAS**: emissão real de boleto (unificado e
  separado) e webhook de pagamento, validadas na entrega atual.
- **Isolamento multi-tenant em produção**: o HUB já roda com `empresa_id`
  injetado em toda query, para que empresas não sejam expostas aos dados das
  outras.
- **Integrações reais**: Google Drive para documentos, OAuth PKCE, WhatsApp
  via Meta Cloud API, ASAAS de cobrança; todas com configuração por empresa.
- **Auditável**: registrar quem editou o que está na tela do cliente, sem
  depender de planilha.

---

## 8. Gatilhos de venda e respostas a objeções

### Gatilho: "estamos bem com planilha"
> O custo real de manter dados soltos é o erro e o tempo gasto. Com o HUB,
> você deixa a ferramenta apontar o que falta a cada cliente e o que está
> pronto, em vez de procurar em planilhas e Drive.

### Gatilho: "é caro para o nosso tamanho"
> Existe o plano Starter (uso diário completo) e o plano teste sem cobrança
> de 14 dias. Recomenda-se começar com o teste, registrar o estado atual e
> medir o tempo economizado antes de decidir.

### Gatilho: "não quer dar dados para mais um sistema"
> O HUB é multi-tenant: cada empresa vê somente os próprios dados, e o
> cliente que usa o sistema é dono da base até o cancelamento (nunca
> apagada de imediato, e somente-leitura se o plano ficar suspenso).

### Gatilho: "preciso de testar antes de pagar"
> O plano teste dá acesso integral com 2 usinas, 50 UCs e 1 usuário por 14
> dias. Valor de venda é demonstrável em duas semanas.

### Gatilho: "vou continuar usando o Google Drive"
> O HUB organiza documentos em pastas que podem ser orientadas, e o Drive
> continua como storage real. Não precisa decidir sozinho a migração — o
> sistema concede espaço para falar com o cliente sobre o que quer manter.

### Gatilho: "preciso de suporte"
> A venda inclui a configuração inicial de conta, plano escolhido, WhatsApp
> e e-mail por empresa, e a migração de documentos. O suporte é feito com o
> cliente quem define o momento.

---
## 9. Próximo passo

Para fechar uma venda:

1. **Prova gratuita de 14 dias** (plano teste, sem cobrança);
2. **Toque** com o cliente para medir o estado atual (quantos clientes
   sem UC, quantas pendências, quantos boletos/avaliados a mão);
3. **Checkout** com o plano escolhido (IAAS/ASAAS);
4. **Onboarding** de cadastro, WhatsApp, e-mail e migração de documentos.

---

## 10. Call to action

Para iniciar o teste ou receber uma demonstração na sua operação, entre em
contato com o suporte do HUB ou acesse o login:

- [Login do HUB]([URL_DO_APP]/login)
- Telefone/WhatsApp: [seu número]
- E-mail: [seu e-mail]

> **Matriz de uso sugerida:** o cliente responde o formulário abaixo antes
> do teste. Preencha junto com o proprietário da operação.

**Checklist de diagnóstico (antes do teste):**
- Quantos clientes têm cadastrados?
- Quantas UCs sem usina ligada?
- Quantos documentos foram subidos no último mês?
- Quantos boletos/avaliados a mão há no sistema?
- Quanto tempo média é gasto por mês com rateio manual e cobrança?
