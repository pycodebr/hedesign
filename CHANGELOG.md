# Changelog

Todas as mudanças publicadas do hedesign. O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e as versões seguem o [SemVer](https://semver.org/lang/pt-BR/).

## 1.1.0 (2026-12-09)

Versão menor: só acrescenta. Classes, atributos e APIs da 1.0 continuam com o mesmo comportamento.

### Adicionado

- Atividade da IA mais completa (`he-job`, `HE.presence.renderActivity`): etapa atual e total (`stage`, `stages`), faixa
  de tempo em texto (`estimate`), barra de percentual que nunca anda para trás (`percent`), botão Parar com o estado
  Parando até a aplicação confirmar (`canStop`), resumo da entrega com Abrir (`summary`, `changes`) e causa da falha com
  Tentar de novo (`error`). Eventos canceláveis `he:job-stop`, `he:job-retry` e `he:job-open` no `document`, com
  `{id, el}`. `HE.presence.renderJob(pedido)` devolve um item só. Sem os campos novos, o item sai como antes.
- Passagem para segundo plano (`he-handoff`): depois de um pedido longo, uma linha diz o que a IA vai fazer, quanto
  costuma levar, onde acompanhar e que haverá aviso.
- Estados de região (`he-region` com `data-state` em `loading`, `ready`, `empty`, `error` e `stale`) e
  `HE.region.set(el, estado, opções)`: esqueleto com `aria-busy`, erro com Tentar de novo, dado antigo com a idade e o
  botão Atualizar. Eventos `he:region`, `he:region-retry` e `he:region-refresh`.
- Faixa global de sem conexão (`he-offline`), anunciada por `aria-live`, e `HE.net` (`get`, `set`, evento `he:net`),
  ligado aos eventos `online` e `offline` do navegador. O `<html>` recebe `he-is-offline`.
- Aviso de itens novos no topo da lista (`he-newitems`, `HE.newItems(el, {count, label, onShow})`): a lista nunca se
  reordena sozinha e o aviso é lido de forma educada.
- Central de avisos: sino com contador na barra do topo (`he-bell`, `data-he-notices`) e gaveta agrupada em Precisa de
  você, Ficou pronto, Problema e Informativo (`he-notices`, `he-notice`). `HE.notices` (`set`, `get`, `unread`, `open`,
  `close`, `markRead`) e evento `he:notice-open`. O contador usa `HE.counts`.
- Seletor de organização no topo do menu lateral (`he-org`, `he-org__btn`, `he-org__pop`, `data-he-org`, `HE.org`):
  organização atual marcada, busca a partir de sete, teclado completo e versão do menu recolhido com o símbolo e a dica.
  Evento `he:org`.
- Mover para em `HE.dnd` (`moveMenu: true` ou `data-he-move-menu`): botão `he-move` em cada item com o menu das zonas e
  Subir e Descer, que chama o mesmo `onDrop` com `pointer: "menu"` e o mesmo Desfazer. Alternativa de ponteiro ao arrasto
  (WCAG 2.2, critério 2.5.7). `refresh()` liga os itens que entram depois.
- Preferência de movimento do produto: `html[data-he-motion="reduce"]` tem o mesmo efeito de `prefers-reduced-motion` em
  todo o CSS (o build copia cada bloco de movimento reduzido) e no JS. `HE.motion` (`get`, `pref`, `set`), evento
  `he:motion`, guardado em `localStorage["he.motion"]` e aplicado pelo `hedesign-theme.js` antes da primeira pintura.
- Tabela: seletor de colunas lembrado por tabela (`data-he-columns`, `data-he-table`, `HE.table`, evento `he:columns`)
  e cartões no celular (`he-table--cards`), com rótulo e valor a partir de `data-label` ou do cabeçalho.
- Caixa de conversas (`he-inbox`, `he-convo`, `HE.inbox`, `data-he-pane`, evento `he:pane`): três colunas no computador,
  duas no tablet e uma coisa por vez no celular, com o campo de resposta fixo no rodapé.
- Andamento (`he-progress`, `--ai`, `--sm`) e barra de ação ao alcance do polegar (`he-actionbar`, `--static`).
- Toque: com ponteiro grosso, botões pequenos, chips, ordenação da tabela e botões da barra do topo ganham 40 px, o botão
  principal 48 px e os campos 16 px; no celular, o botão principal tem 48 px. Gaveta sem rodapé respeita a área segura.
- Cinco ícones: `bell`, `wifi_off`, `columns`, `move` e `stop` (87 no total).
- Exemplos: `tabela.html` (filtros, colunas, cartões no celular, itens novos, região e revisão em segundo plano),
  `conversas.html` (caixa de conversas) e `etapas.html` (fluxo guiado em etapas, salvar a cada etapa, Fazer depois e a
  IA melhorando o texto longo). O painel ganhou Primeiros passos, a casca dos exemplos ganhou o seletor de organização e
  o sino de avisos, o planejamento ganhou Mover para e os ajustes, o interruptor de movimento reduzido.
- Documentação: seções Caixa de conversas, Estados de região, itens novos e conexão e Central de avisos, e partes novas
  em Movimento, Casca, Campos, Quadro, Passos, Números e IA. Receitas novas em `receitas-de-tela.md` e a passagem para
  segundo plano em `ia-presente.md`.
- O arquivo único `docs/hedesign.html` passou a levar o CSS compacto, para caber no limite de tamanho do repositório.

### Corrigido

- `HE.dnd(...).destroy()` cancela a recolocação dos botões Mover para que estava agendada para o próximo quadro. Antes,
  um item movido logo antes do `destroy` podia trazer os botões de volta depois de a área ser desligada.

### Testes

- `tests/js/test_js.py` confere atividade, estados de região e conexão, itens novos, central de avisos, seletor de
  organização, Mover para, movimento reduzido do produto, tabela, caixa de conversas e o contraste dos componentes novos
  nos dois temas, com teclado e em 1440 e 390 px.
- `tests/pages.py` passa as telas novas e o painel também por 360, 390 e 768 px com toque: alvos de 40 px (48 px no botão
  principal), campos de 16 px, nada cortado, tabela em cartões, conversa em tela inteira com o campo no rodapé, barra de
  ação ao alcance do polegar, central de avisos como folha que sobe de baixo e `env(safe-area-inset-*)` no CSS.
- O teste `menu_recolhido` mede a rolagem a partir da posição em que a lista ficou depois de o ponteiro chegar ao item.
  No CI, o item começava fora da vista, a lista já rolava antes da medida e o teste falhava desde a 1.0.2. Ao expandir de
  volta, o teste espera a transição de largura do menu antes de medir o nome.

## 1.0.2 (2026-11-27)

### Corrigido

- Menu lateral recolhido: a lista de itens voltou a rolar dentro do menu e o rodapé, onde fica o botão de expandir,
  não sai mais da janela. Antes, com mais itens do que cabiam na altura da janela, o rodapé era empurrado para fora e
  não havia como expandir o menu de novo.
- A dica com o nome do item no menu recolhido passou a ser fixa na janela, ao lado do menu, para não ser cortada pela
  lista que rola. O `hedesign.js` informa a altura do item em `--he-tip-y`.
- Com o menu aberto, a dica dos itens não aparece mais por cima do item vizinho repetindo o nome que já está escrito.
- No menu recolhido, o nome do item continua disponível para o leitor de tela, e um item sem `he-side__icon` mostra a
  inicial do nome no lugar de ficar em branco.
- Documentação: cada seção do menu ganhou ícone e dica. Sem eles, o menu recolhido ficava vazio. O gerador
  (`tools/docs.py`) agora exige o ícone na linha `<!-- nav: Grupo | Título | ícone -->`.
- Documentação e exemplos: a dica do botão do rodapé diz "Expandir menu", a ação disponível com o menu recolhido.

### Testes

- `tests/js/test_js.py` confere o menu recolhido com mais itens do que cabem na janela: rolagem, botão de expandir
  alcançável, ícone ou inicial em todo item e posição da dica com ponteiro, rolagem e teclado.
- `tests/pages.py` recolhe e expande o menu da documentação e de cada exemplo em uma janela baixa.

## 1.0.1 (2026-11-26)

### Corrigido

- `LICENSE` só com o texto padrão da licença MIT. A versão 1.0.0 saiu com um parágrafo a mais no fim, que citava um
  arquivo que não existe neste repositório e impedia o GitHub de reconhecer a licença. Os componentes de terceiros
  continuam descritos em `THIRD_PARTY.md`.
- `tests/check_repo.py` passou a conferir o texto do `LICENSE`.

## 1.0.0 (2026-11-25)

Primeira versão pública.

### Sistema

- Tokens dos temas claro e escuro: fundo e superfícies, cinco degraus de tinta, linhas, destaque, estados, a cor da IA,
  seis tons com quatro papéis cada, tipografia, espaço, forma, elevação e movimento.
- Tema por `data-he-theme` no `<html>` ou em qualquer elemento (ilhas de tema), com `hedesign-theme.js` para aplicar
  antes da primeira pintura e reserva por `prefers-color-scheme` quando não há script.
- Casca: menu lateral que recolhe, barra do topo, barra da área que se aperta sozinha, barra inferior no celular e
  campo de pedido à IA fixo no rodapé.
- Componentes: botões, campos, compositor, selos, alternador, chips, abas, cartão em cinco formas, quadro, calendário,
  grade, passos, painéis, conferências, indicadores, barras, colunas, tabela, lista, interruptor, tela de ajustes,
  vazio, esqueleto, erro, avisos com Desfazer, gaveta, folha, camada de detalhe, menu, paleta de comandos, orbe,
  presença, brilho de trabalho, pergunta e permissão da IA, conversa, linha do tempo, estúdio com moldura de aparelho,
  carrossel, vídeo vertical, marcadores de comentário, barra de decisão, carimbo, recortes em mural, destaque do dia e
  envio de arquivos.
- 82 ícones de traço em sprite.
- `hedesign.js` (`window.HE`), sem dependências.

### Para agentes

- `DESIGN.md` no formato do Google, `llms.txt` e três skills: `hedesign`, `hedesign-telas` e `hedesign-auditoria`.
- Comando `hedesign` (`add`, `audit`, `docs`, `doctor`, `update`) e instalador sem sudo para Claude Code, Codex,
  Gemini CLI, OpenCode, Cursor e Hermes.
- Tokens em JSON (DTCG), CSS isolado e tema para Tailwind v3 e v4.

### Documentação

- Documentação viva em `docs/index.html`, versão em arquivo único em `docs/hedesign.html` e onze telas de exemplo.
