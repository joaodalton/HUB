# HUB — Regras de execução para agentes

## Fonte de verdade e ordem de leitura

1. Leia `Documentos/md/product/VISAO.md` inteiro antes de iniciar uma tarefa. Ele é a visão canônica.
2. Leia `Documentos/md/history/PROGRESS.md` para saber o estado comprovado e a próxima entrega.
3. Consulte `Documentos/md/architecture/API_CONTRACTS.md`, `Documentos/md/architecture/PENDENCIAS.md`, `Documentos/md/architecture/RATEIO.md`, `Documentos/md/compliance/SECURITY.md` e `Documentos/md/architecture/DEPLOY.md` quando a mudança tocar seus domínios.
4. Inspecione os contratos e o código existente relacionado à tarefa antes de implementar.

Em caso de conflito, siga esta ordem de precedência:

1. instrução explícita do usuário na tarefa atual;
2. `Documentos/md/product/VISAO.md`;
3. documentação específica do domínio;
4. contratos e código existente.

Se documentação e implementação divergirem de forma relevante para a tarefa, não escolha silenciosamente. Identifique a divergência e determine se ela exige decisão do usuário conforme as regras de autonomia deste arquivo.

## Fonte canônica dos agentes

As definições autoritativas dos agentes estão em `.claude/agents/`. Outras superfícies (`.paperclip-agent-bundles/`, `.codex/agents/`) são legadas e podem divergir; em caso de conflito, `.claude/agents/` prevalece.

## Mapeamento de agentes

| Agente | Arquivo | Modelo |
|--------|---------|--------|
| HUB Backend Developer | `.claude/agents/hub-backend-developer.md` | Sonnet 5 |
| HUB Backend Reviewer | `.claude/agents/hub-backend-reviewer.md` | Sonnet 5 |
| HUB Frontend Developer | `.claude/agents/hub-frontend-developer.md` | Sonnet 5 |
| HUB Frontend Reviewer | `.claude/agents/hub-frontend-reviewer.md` | Sonnet 5 |
| HUB Security Reviewer | `.claude/agents/hub-security-reviewer.md` | Sonnet 5 |
| HUB Code Reviewer | `.claude/agents/hub-code-reviewer.md` | Sonnet 5 |

---

## Prioridade de entrega

1. Segurança, isolamento por empresa, recuperação de regressões e migrations.
2. Fluxos operacionais usáveis de ponta a ponta, incluindo backend, frontend e documentação na mesma entrega.
3. V1.5 conforme `Documentos/md/product/VISAO.md`, depois V2 financeiro e os itens posteriores na ordem definida pela visão.

Não declarar uma tarefa concluída sem evidência de validação, registrada em `Documentos/md/history/PROGRESS.md` pelo orquestrador.

---

## Papel do agente

O agente pode atuar como:

- implementador técnico;
- revisor;
- testador;
- especialista de domínio;
- orquestrador.

O papel atual deve ser determinado pela tarefa recebida.

Quando atuar como implementador:
- investigue a implementação existente;
- implemente a menor mudança correta e completa;
- valide o resultado;
- não aprove a própria implementação como revisão independente.

Quando atuar como revisor:
- não implemente inicialmente;
- revise comportamento, contratos, regressões, tenancy, migrations e testes;
- retorne PASS ou CHANGES_REQUIRED com evidências.

Quando atuar como testador:
- não altere comportamento de produto;
- execute testes, builds, migrations e verificações relevantes;
- reporte exatamente o que passou e falhou.

Quando atuar como orquestrador:
- preserve o contexto arquitetural;
- decomponha a tarefa;
- identifique dependências;
- delegue trabalhos independentes;
- mantenha implementador, revisor e testador separados quando possível;
- consolide os resultados;
- não considere a tarefa concluída antes da validação final.

## Orquestração em ondas

Quando o ambiente suportar subagentes ou agentes especializados, use os papéis
registrados em `.codex/config.toml` e definidos em `.codex/agents/`:

- `backend` para Flask e SQLAlchemy;
- `frontend` para React e Vite;
- `data_migration` para schema, Alembic e dados;
- `reviewer` para revisão transversal, incluindo segurança;
- `tester` para testes e validação.

Esses perfis podem ser selecionados pelo Codex como tipos de subagente.

Outros orquestradores, como Hermes, devem reproduzir as mesmas responsabilidades usando seus próprios mecanismos de delegação.

## Roteamento de modelos (GOAT)

Aplique também quando o Hermes atuar como orquestrador. A métrica é **custo por tarefa resolvida**, não custo por token.

### Perfis de execução e effort

Estes são perfis de orquestração, não definições de agentes — as definições autoritativas continuam em `.claude/agents/`.

| Perfil | Quando usar | Effort inicial |
|--------|-------------|----------------|
| Sol | tarefa bem definida, escopo pequeno ou incremental, arquitetura existente | `medium` |
| Astra | ambiguidade, arquitetura, segurança, pagamento, webhook, migration complexa, impacto transversal | `high` |

* Ajuste o effort antes de trocar de modelo. Trocar o modelo no meio da sessão recarrega o contexto e quebra o prompt cache.
* Não use o modelo mais caro como default; reserve-o para escalonamento.

### Escalonamento

* Após `CHANGES_REQUIRED` ou `BLOCK`, faça **uma** retry devolvendo os findings com evidência ao implementador.
* Se o problema foi arquivo pulado ou teste não executado → aumente o **effort** do mesmo perfil.
* Se o agente tinha contexto completo e ainda errou → suba o **perfil** (Sol → Astra).
* Persistindo o BLOCK após a retry, pare e solicite decisão ao usuário. Não repita correções indefinidamente.
* Nunca aceite a própria implementação como revisão independente.

### Memória de rotas

* O orquestrador registre uma linha por escalonamento em `Documentos/md/history/ROUTING_LESSONS.md`: `<padrão da tarefa> → <perfil que funcionou>`.
* Revise essas linhas periodicamente; regras desatualizadas produzem rotas erradas.

### Medição

* Registre em `Documentos/md/history/PROGRESS.md`, junto com a evidência da entrega: perfil escolhido, risco, effort e se houve escalonamento (custo quando disponível).
* Acompanhe a taxa de escalonamento e os falsos passes (bugs encontrados após o merge). Se quase toda tarefa virar Astra, o roteador colapsou para o perfil caro — reavalie as regras.

## Autonomia e pontos que exigem decisão do usuário

O agente pode decidir autonomamente:

* padrões técnicos de implementação;
* detalhes de UX que não alterem regra de negócio;
* textos de interface;
* organização interna compatível com a arquitetura existente;
* testes;
* migrations reversíveis;
* correções técnicas necessárias para completar a tarefa dentro do escopo.

Solicite decisão do usuário antes de:

* alterar regras de negócio;
* alterar comportamento de produto não definido na especificação;
* disparar automações com efeito externo;
* utilizar credenciais ou dados reais;
* integrar pagamentos ou novos terceiros;
* enviar mensagens reais;
* executar deploy;
* realizar migration destrutiva ou transformação irreversível de dados.

Não solicitar ao usuário decisões que possam ser determinadas com segurança pela especificação, documentação ou código existente.

---

## Regras técnicas obrigatórias

* Preservar identificadores técnicos, tenants, slugs, URLs e dados persistidos, salvo decisão explícita.
* Toda consulta, agregação e mutação de domínio deve respeitar a empresa autenticada.
* IDs pertencentes a outro tenant devem responder como recursos inexistentes.
* Nunca confiar em `empresa_id` enviado pelo frontend como mecanismo de autorização.
* Nunca registrar, retornar ou expor segredos.
* Segredos de infraestrutura devem permanecer em variáveis de ambiente.
* Credenciais específicas por empresa devem utilizar armazenamento cifrado.
* Não introduzir persistência de dados de negócio no frontend ou em `localStorage`.
* Não remover funcionalidades existentes.
* Não alterar comportamentos fora do objetivo da tarefa sem necessidade.
* Não criar arquitetura paralela quando já existir padrão equivalente no HUB.
* Não introduzir dependências novas sem necessidade.
* Uma funcionalidade só está pronta quando interface e API correspondentes estiverem conectadas, quando ambas fizerem parte do fluxo.
* Atualizar `Documentos/md/architecture/API_CONTRACTS.md` no mesmo commit de qualquer alteração de contrato ou endpoint.
* O orquestrador (sessão principal/lead) é o responsável por atualizar `Documentos/md/history/PROGRESS.md` no mesmo commit de qualquer entrega. Os agentes individuais reportam seus resultados e evidências; o orquestrador os registra.
* Atualizar também a documentação operacional ou de domínio afetada.

---

## Preservação e escopo

Antes de criar novo model, service, route, componente, hook, helper, utilitário ou abstração, procure implementação existente que possa ser reutilizada ou estendida.

Evite:

* refatorações não relacionadas;
* abstrações prematuras;
* duplicação de regras de negócio;
* dependências novas sem necessidade;
* mudanças estéticas fora do escopo;
* renomeações sem benefício funcional;
* alterações de contratos não solicitadas;
* reescrita de módulos funcionando apenas por preferência técnica.

Quando encontrar um problema fora do escopo, registre-o como observação em vez de corrigi-lo automaticamente.

Pode corrigi-lo diretamente somente quando o problema:

* impedir a implementação;
* causar regressão direta na tarefa;
* representar vulnerabilidade crítica relacionada à alteração.

**Menor mudança correta e completa > grande refatoração.**

---

## Contratos e dependências

Antes de alterar comportamento existente, localize seus consumidores.

Preserve sempre que possível:

* endpoints;
* métodos HTTP;
* nomes de campos;
* tipos;
* formatos de request e response;
* códigos HTTP;
* identificadores persistidos;
* contratos utilizados pelo frontend;
* compatibilidade com dados existentes.

Quando a tarefa exigir mudança de contrato:

1. identifique todos os consumidores relevantes;
2. atualize os consumidores afetados;
3. atualize `Documentos/md/architecture/API_CONTRACTS.md`;
4. valide o fluxo completo.

Não assuma nomes de arquivos, funções, campos, endpoints ou models. Verifique o repositório.

---

## Banco de dados

Antes de alterar um model persistente:

1. verifique o schema atual;
2. verifique migrations relacionadas;
3. considere os dados existentes;
4. determine se uma migration Alembic é necessária;
5. avalie compatibilidade de upgrade.

Evite migrations destrutivas.

Mudanças devem preservar dados existentes, salvo instrução explícita em contrário.

Nunca considere uma alteração de model concluída quando uma migration necessária estiver ausente.

Quando schema ou dados anteriores forem afetados, valide tanto:

* criação/upgrade a partir de banco vazio;
* upgrade de banco representando o estado anterior.

---

## Implementação de tarefas

A especificação da tarefa informa principalmente **o que deve ser construído**.

O agente deve determinar **onde e como implementar** analisando o repositório.

Arquivos mencionados na tarefa são referências de escopo, não necessariamente a lista completa de arquivos necessários.

O agente pode modificar dependências adicionais quando forem necessárias para completar corretamente a implementação, desde que permaneçam dentro do objetivo da tarefa.

Não transforme lacunas da especificação em novas regras de produto.

Quando houver várias soluções tecnicamente válidas, priorize:

1. arquitetura e padrões existentes no HUB;
2. segurança e isolamento multi-tenant;
3. compatibilidade;
4. reutilização;
5. menor impacto;
6. simplicidade;
7. manutenibilidade.

Somente solicite decisão do usuário nos casos definidos em **Autonomia e pontos que exigem decisão do usuário**.

---

## Implementação completa

Não considere uma tarefa concluída apenas porque a alteração principal foi implementada.

Verifique e atualize, quando necessários, todos os pontos afetados pelo fluxo:

* backend;
* frontend;
* contratos;
* banco e migrations;
* testes;
* documentação.

Não deixe código temporário, mocks, TODOs, fallbacks ou implementações parciais para completar posteriormente, salvo quando a própria especificação da Sprint definir explicitamente uma entrega parcial.

Não utilize mocks ou fallbacks permanentes para mascarar integração incompleta.

Se uma parte necessária não puder ser concluída:

1. informe claramente a limitação;
2. explique o que permanece pendente;
3. não apresente o fluxo como completamente implementado;
4. não registre a funcionalidade como concluída em `Documentos/md/history/PROGRESS.md`.

---

## Validação mínima

Execute validação proporcional ao risco antes de entregar.

### Backend — suíte de regressão

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend\tests
```

### Histórico Alembic em SQLite vazio

```powershell
.\.venv\Scripts\python.exe -m unittest backend.tests.test_sqlite_migrations
```

### Frontend — build de produção

```powershell
npm --prefix frontend run build
```

Além da validação mínima:

* alterações de tenancy ou RBAC devem incluir teste com pelo menos duas empresas;
* alterações financeiras devem incluir testes de cálculo e cenários de erro;
* migrations devem ser validadas em banco vazio;
* quando schema ou dados existentes forem tocados, validar também upgrade a partir do estado anterior;
* alterações de contratos devem validar os consumidores afetados;
* correções de regressão devem incluir, quando viável, teste que reproduza o problema corrigido.

Nunca afirmar que teste, build, migration ou validação passou se não foi realmente executado.

---

## Revisão antes da entrega

Antes de considerar uma implementação concluída:

1. revise `git diff`;
2. verifique alterações acidentais;
3. procure duplicação introduzida;
4. verifique imports e código não utilizados;
5. verifique referências quebradas;
6. revise contratos afetados;
7. revise isolamento por empresa;
8. verifique migrations;
9. execute a validação proporcional ao risco;
10. atualize a documentação exigida;
11. reporte a evidência de validação ao orquestrador, que a registra em `Documentos/md/history/PROGRESS.md`.

Não reverta alterações existentes do usuário que não pertençam à tarefa.

Não execute operações Git destrutivas sem autorização explícita, incluindo:

* `git reset --hard`;
* force push;
* exclusão de branches;
* limpeza destrutiva;
* reescrita de histórico compartilhado.

---

## Formato da entrega do agente

Após implementar uma tarefa, responda de forma objetiva.

### Implementado

Resumo do comportamento entregue.

### Arquivos alterados

Arquivos criados, modificados ou removidos e sua finalidade.

### Validação

Comandos, testes, builds e verificações realmente executados, com seus resultados.

### Impactos

Comportamentos existentes potencialmente afetados e como a compatibilidade foi preservada.

### Observações

Problemas encontrados fora do escopo, limitações ou pontos que mereçam Sprint futura.

### Documentação

Documentos atualizados, incluindo `Documentos/md/history/PROGRESS.md` quando aplicável.

Não reproduza arquivos completos na resposta quando eles já tiverem sido modificados diretamente no repositório.

---

## Regra final

A tarefa informa **o que deve ser construído**.

`Documentos/md/product/VISAO.md` informa **o que o HUB deve ser**.

A documentação de domínio informa **as regras específicas do sistema**.

O repositório informa **como o HUB está implementado atualmente**.

O agente deve determinar **onde e como implementar** respeitando essas fontes e sua ordem de precedência.

**Entenda → investigue → implemente → teste → revise → documente.**
