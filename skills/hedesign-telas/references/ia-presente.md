# A IA presente: onde ela aparece e como

O hedesign trata a IA como uma colega que trabalha no mesmo sistema. Ela tem um lugar fixo para receber pedidos, uma
cor só dela e três sinais para mostrar o que está fazendo. A pessoa nunca precisa procurar a IA nem adivinhar o estado.

## Os sete pontos de contato

| Onde | O que | Como |
|---|---|---|
| Rodapé de toda tela | Campo de pedido | `he-dock` com `HE.dock.setContext` e `HE.dock.setSuggestions` da tela |
| Barra da área | Presença | `he-presence[data-he-presence]`; clique abre a atividade |
| Estado vazio | Primeiro passo | `he-btn--ai` que preenche o campo: `HE.dock.focus("Sugira 5 ideias")` |
| Item | De quem é a vez e brilho | `he-who[data-who]`; `HE.glow(el, true, "IA escrevendo")` |
| Topo da lista | Pergunta | `he-question` com respostas em botões |
| Paleta | Último resultado | "Pedir à IA: texto digitado" |
| Calendário e listas | Sugestão | item `is-suggestion` (tracejado) com aceitar e dispensar |

## Ciclo de um pedido

1. **A pessoa pede** no campo, com as etiquetas de contexto que a tela pôs lá (tela, período, item, parte).
2. **Recebido:** o campo limpa, o orbe passa a `working`, o item alvo ganha o brilho e a tarefa entra na atividade.
3. **Em andamento:** a atividade mostra o passo atual em palavras ("Escrevendo a lâmina 4 de 7").
4. **Dúvida:** a presença passa a `waiting`, a pergunta aparece no topo com respostas prontas.
5. **Permissão:** antes de qualquer efeito fora do sistema (publicar, enviar, apagar), `he-approval` mostra a ação
   exata, com permitir, permitir sempre e negar.
6. **Entrega:** o brilho sai, o item muda de etapa e de dono ("com você"), um aviso do tipo `ai` conta o que ficou
   pronto, e a versão nova fica registrada com a diferença marcada.
7. **Falha:** a tarefa fica em "não concluíram" com o motivo em uma frase e o botão de tentar de novo.

## Atividade completa

Cada pedido na atividade (`HE.presence.renderActivity`) diz, com o que a aplicação souber:

- o passo em palavras e a etapa (`stage` e `stages`: "Etapa 2 de 5");
- a faixa de tempo em texto, quando houver estimativa honesta (`estimate`: "Costuma levar de 2 a 4 minutos");
- o percentual (`percent`), só quando ele é real; a barra nunca anda para trás;
- Parar (`canStop`), que mostra Parando até o servidor confirmar (`he:job-stop`);
- no fim, o resumo da entrega (`summary`, `changes`) com Abrir; na falha, a causa em uma frase (`error`) com Tentar de
  novo (`he:job-retry`).

## Passagem para segundo plano

Pedido que leva mais que alguns segundos não prende a pessoa na tela. Logo depois do envio, uma linha `he-handoff`
confirma, em quatro partes:

1. **O que será feito**, com o objeto: "A IA vai revisar as legendas dos 8 itens e marcar o que mudou."
2. **A faixa de tempo**: "Costuma levar de 2 a 4 minutos." Nunca um número exato que pode falhar.
3. **Onde acompanhar**: "Acompanhe na atividade", com o botão Ver a atividade.
4. **Que haverá aviso**: "Você recebe um aviso quando terminar."

```html
<div class="he-handoff" role="status">
  <span class="he-orb" data-state="working" aria-hidden="true"></span>
  <div class="he-handoff__text"><b>A IA vai revisar as legendas dos 8 itens e marcar o que mudou.</b>
    <small>Costuma levar de 2 a 4 minutos. Acompanhe na atividade; você recebe um aviso quando terminar.</small></div>
  <div class="he-handoff__actions"><button type="button" class="he-btn he-btn--sm">Ver a atividade</button></div>
</div>
```

Depois disso: o pedido entra na atividade com etapa, faixa de tempo, percentual e Parar; a linha sai quando ele termina;
a entrega vira um aviso Ficou pronto na central (`HE.notices`) e um aviso `ai` com Ver. Se falhar, o aviso é da classe
Problema, com a causa. O exemplo `tabela.html` faz o ciclo inteiro.

```js
HE.dock.onAsk = async ({ prompt, context, action }) => {
  const tarefa = await api.criarPedido({ prompt, context, action });   // enquanto espera, o campo fica "enviando"
  HE.presence.set({ state: "working", working: tarefa.emAndamento });
  if (context.item) HE.glow(document.querySelector(`[data-id="${context.item}"]`), true, "IA trabalhando");
};
servidor.on("tarefa", (t) => {                                        // tempo real: uma conexão para a tela toda
  HE.presence.set({ state: t.esperando ? "waiting" : t.emAndamento ? "working" : "idle", working: t.emAndamento, waiting: t.esperando });
});
```

## Contexto e sugestões por tela

- A etiqueta da tela entra sempre. Com um item aberto, entra a do item; com uma parte selecionada, a da parte.
- A pessoa pode tirar qualquer etiqueta no "x". O pedido vai só com as que ficaram.
- Três ou quatro sugestões por tela, escritas como ação ("Montar a próxima semana"), não como pergunta.
- Sugestão com `send: true` envia direto; use só para pedidos sem ambiguidade.

## Regras de confiança

- A IA **propõe**; a pessoa **decide**. O que ela cria nasce como rascunho ou sugestão tracejada.
- Nada que a IA fez é trocado em silêncio. Sempre há versão, diferença e restaurar.
- Efeito externo pede permissão com a ação escrita por extenso, nunca um resumo.
- O que a IA afirma com base em fonte mostra a fonte (`he-clip__sources`, "4 fontes").
- A cor da IA só aparece onde ela age. Um botão comum nunca é violeta.
- Enquanto a IA mexe em um item, a pessoa ainda pode abrir e ler, e a tela diz o que ainda vai mudar (`he-glow--veil`).

## Texto da IA na interface

- Presença: "IA livre", "Trabalhando em 2", "Esperando você".
- Segundo plano: o que vai fazer, a faixa de tempo, onde acompanhar e o aviso ("Costuma levar de 2 a 4 minutos").
- Passo: verbo no gerúndio e o objeto ("Lendo a referência", "Escrevendo a lâmina 4 de 7").
- Pergunta: uma frase, com duas a quatro respostas prontas e curtas.
- Entrega: o que ficou pronto e onde ("Texto pronto em 5 erros no seu primeiro agente").
- Falha: o que aconteceu, sem jargão ("A busca não respondeu a tempo").
- Dê à IA do seu produto um nome próprio se fizer sentido; o orbe e a cor continuam os mesmos.
