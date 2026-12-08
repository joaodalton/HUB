# (c) Landing — seção Copel / Paraná

Objetivo: quem chega na landing e opera geração distribuída no Paraná precisa
se reconhecer em 5 segundos e ter um próximo passo de **baixo compromisso**
(o diagnóstico), não um "compre agora".

> **Status: aplicado em 16/11/2026.** O bloco já está em
> `HUB\landing\index.html`, entre o fim de `#comparativo` e `<!-- EM BREVE -->`
> (+50 linhas, CRLF preservado, sem BOM). As instruções de inserção abaixo
> ficam como referência para futuras edições ou para reaplicar em outra página.
> A prévia `secao-copel-parana.html` continua sendo a fonte do bloco.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `secao-copel-parana.html` | Prévia completa e navegável, no mesmo visual da landing. Abra no navegador. |
| `LEIA-ME.md` | Este arquivo: onde inserir, o que trocar e o que não prometer. |

A seção pronta para colar começa em `<!-- COPEL / PARANÁ -->` e termina no
`</section>` que fecha `#copel-parana`. Os blocos de comentários com `====` e
o resto do arquivo (aviso de prévia, nav, rodapé) existem só para você ver a
seção em contexto e **não devem ser copiados**.

## Como pré-visualizar

Abra `secao-copel-parana.html` direto no navegador (duplo clique) ou:

```powershell
Start-Process "HUB\vendas\03-landing\secao-copel-parana.html"
```

Teste em três larguras: ~1440 px, ~768 px e ~390 px. A seção usa
`grid-template-columns: repeat(auto-fit, minmax(min(400px, 100%), 1fr))`,
então ela vira uma coluna sozinha no celular, sem media query.

## Como inserir na landing

> Já executado. Passos mantidos como referência.

Arquivo de destino: `HUB\landing\index.html`.

1. Localize o fim da seção de comparativo:

   ```html
       </div>
     </div>
   </section>

   <!-- EM BREVE -->
   ```

   O `</section>` acima é o que fecha `#comparativo` (hoje na linha 197).

2. Cole o bloco entre `</section>` e `<!-- EM BREVE -->`, mantendo o comentário
   `<!-- COPEL / PARANÁ -->` junto. O resultado fica:

   ```html
     </section>

     <!-- COPEL / PARANÁ -->
     <section id="copel-parana" style="border-top: 1px solid #d5dde8;">
       ...
     </section>

     <!-- EM BREVE -->
   ```

3. Salve e recarregue a landing. Nada mais precisa ser alterado: a seção usa
   apenas estilos inline e as mesmas cores do resto da página.

Por que ali: depois do comparativo, o visitante já entende o que o HUB faz e
antes de ver "Em breve" e "Planos" ele vê que existe uma versão feita para a
operação dele. Se você preferir testar outra posição, a seção funciona em
qualquer ponto — ela não depende de JavaScript.

### Link no menu (opcional)

Na prévia existe um item de nav `Copel · Paraná` apontando para
`#copel-parana`. **Ele não faz parte do bloco de colagem.** Se quiser, adicione
manualmente ao `<nav>` da landing:

```html
<a class="nav-link" href="#copel-parana">Copel · Paraná</a>
```

Só faça isso se a seção realmente entrar na página; link para âncora
inexistente é pior do que não ter link.

## O que foi decidido e por quê

### CTA é o diagnóstico, não o checkout

O botão leva ao WhatsApp com a mensagem já escrita:
`Quero o diagnóstico da minha operação no Paraná`.

Isso é proposital:

- o público é de dezenas de operações no Paraná, não de milhares — conversa
  vende melhor que formulário;
- `SAAS_BILLING_READY=false` e o autoatendimento pós-pagamento (V1.5-B) ainda
  não estão prontos; mandar para `/checkout.html` hoje cria atrito comercial;
- diagnóstico de 20 minutos qualifica antes de prometer produto.

Quando o checkout estiver pronto, troque o CTA ou adicione um secundário
"Ver planos" — sem remover o diagnóstico.

### Números de contato

O link usa o WhatsApp **já existente** na landing (`5519998613783`) e o texto
"ou falar por e-mail" aponta para `#contato`, que já traz
`gestaodeenergia@hub.com.br`. Não inventei contato novo. Se o número ou o
e-mail mudarem, atualize os dois lugares (`#copel-parana` e `#contato`) para
não ficarem divergentes.

### Seção só em português, de propósito

A seção **não tem `data-i18n`**. O script da landing só traduz chaves que
existem no `DICT`; sem atributo, o bloco permanece em PT quando o visitante
troca para EN/FR. Isso é intencional: o alvo é empresa paranaense atendida
pela Copel, e traduzir "rateio", "UC" e "Copel" para EN não ajuda ninguém.

Se um dia quiser traduzir, adicione `data-i18n="copel.*"` nos textos **e** as
entradas correspondentes no `DICT`. Sem as entradas, o script simplesmente
ignora a chave e o texto continua em PT — ou seja, não quebra o seletor de
idioma.

### Honestidade sobre o que ainda não existe

O card termina com um selo âmbar **"Em breve"** para leitura automática de
protocolo e fatura na Copel. É o mesmo tratamento que a landing já dá em
`#comparativo` e na seção "Em breve".

Não prometa, nesta seção:

- robô que lê a AVA ou envia rateio sozinho (V6.0, sem prazo);
- integração nativa com o portal da Copel;
- logos de clientes, depoimentos, "+200 operações", selos de avaliação;
- "IA" — o que resolve aqui é pendência automática, rateio e cobrança.

Se surgir um cliente disposto a dar depoimento com nome e número, aí sim vale
adicionar — com autorização por escrito.

## Checklist antes de publicar

- [x] Colei o bloco entre `#comparativo` e `<!-- EM BREVE -->`.
- [x] O `id="copel-parana"` aparece uma única vez no arquivo.
- [x] Nenhum `data-i18n` novo foi adicionado sem entrada no `DICT`.
- [ ] Testar o link do WhatsApp em um celular real (mensagem já vai preenchida).
- [x] "ou falar por e-mail" leva a `#contato` e o e-mail está correto.
- [x] Testei em 390 px, 768 px e 1440 px — na landing real, já com a seção.
- [x] O seletor PT/EN/FR continua funcionando e a seção permanece em PT.
- [x] Não entraram logos, números ou depoimentos inventados.

## Validação já executada

Estrutura e conteúdo:

- Estrutura HTML verificada com parser (`html.parser`): todas as tags abrem e
  fecham, sem aninhamento inválido.
- `data-i18n` na seção: **0** ocorrências.
- IDs: apenas `copel-parana`, sem duplicata.
- Links: 6 âncoras internas + 1 `https://wa.me/...` com `target="_blank"` e
  `rel="noopener"`.
- Texto do WhatsApp decodificado corretamente:
  `Quero o diagnóstico da minha operação no Paraná`.
- Nenhum placeholder (`[WHATSAPP_URL]`, `[EMAIL]`) restante no bloco.
- Inserção aplicada em `HUB\landing\index.html` entre `#comparativo` e
  `<!-- EM BREVE -->`: `git diff --stat` = **+50 linhas, 1 arquivo**, sem
  remoção de nenhuma linha existente. O arquivo continua sem BOM e com CRLF.
- Depois da inserção, a landing inteira passa pelo parser sem erro de
  aninhamento, `<section>` = `</section>` = 7 e `id="copel-parana"` = **1**.
- Seletor de idioma exercitado de verdade em Chromium headless (CDP), em
  1440 px e 390 px, alternando PT → EN → FR → PT: `documentElement.lang` muda
  (`pt-BR`/`en-US`/`fr-FR`), o `<select>` acompanha, a seção continua com
  `0` elementos `data-i18n` e o mesmo texto em PT, e `scrollWidth` nunca passa
  da viewport.

Layout medido em Chromium headless (DevTools Protocol), **na landing real**:

| Largura | Colunas do grid | Estouro horizontal | Altura da seção |
|---|---|---|---|
| 1440 px | `536px 536px` | não (`scrollWidth` = 1440) | 527 px |
| 768 px | `720px` | não (`scrollWidth` = 768) | 811 px |
| 390 px | `342px` | não (`scrollWidth` = 390) | 1073 px |

Nenhum elemento da seção passa da borda da viewport em nenhuma das três
larguras. O botão do CTA mede **48 px** de altura (mínimo recomendado: 44 px).

Contraste (WCAG 2.2 AA), calculado sobre as cores reais:

| Texto | Combinação | Razão | Mínimo |
|---|---|---|---|
| CTA | `#0b0f19` sobre `#f0713a` | 6.50:1 | 4.5:1 |
| Sobretítulo | `#c2410c` sobre `#f6f8fb` | 4.87:1 | 4.5:1 |
| Parágrafo e nota | `#475569` sobre `#f6f8fb` | 7.12:1 | 4.5:1 |
| Corpo do cartão | `#0f172a` sobre `#ffffff` | 17.85:1 | 4.5:1 |
| Rótulo do cartão | `#475569` sobre `#ffffff` | 7.58:1 | 4.5:1 |
| Selo "Em breve" | `#92400e` sobre `#fff9e9` | 6.75:1 | 4.5:1 |

O que **não** foi validado por mim: leitura em leitor de tela real e o
comportamento do link `wa.me` em aparelho físico. O parser garante a
semântica (`h2`, `h3`, `ol`/`li`, `aria-hidden` nos números decorativos), mas
um teste manual com TalkBack/NVDA continua recomendado antes de publicar.
