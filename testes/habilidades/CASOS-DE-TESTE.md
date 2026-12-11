# Casos de teste das habilidades do Gemini

Testes das três habilidades (`gemini/habilidades/`) nas categorias da avaliação de agentes da Microsoft (Copilot Studio):
dentro do escopo, paráfrase, ambíguo, informação ausente, fora do escopo e escalonamento. Cada caso segue o modelo da
Microsoft: cenário, pedido de teste, resposta esperada e critério de aceite.

A coluna **Regra** diz qual parte do `SKILL.md` cobre o caso. Todo caso tem uma regra escrita: se a habilidade falhar,
o problema é o Gemini não seguir a regra (ajuste a redação), e não a falta dela.

## Como rodar

1. **Anexos:** todos em `testes/habilidades/anexos/`. São da reunião de exemplo (fictícia), já preparada e anonimizada.

   | Arquivo | O que é |
   |---|---|
   | `transcricao.md`, `participantes.md` | entrada normal da etapa 1 e da etapa 3 |
   | `extracao.json`, `recorte-chave.md` | entrada normal da etapa 2 (etapa 1 já aprovada) |
   | `requisitos.json` | entrada normal da etapa 3 (etapas 1 e 2 aprovadas) |
   | `transcricao-bruta.txt` | arquivo do Google Meet sem preparação (sem `[T-001]`) |
   | `transcricao-sem-privacidade.md` | numerada, mas com os nomes reais (a anonimização não rodou) |
   | `extracao-rascunho.json` | resposta da etapa 1 que não passou pelo script (evidências em `trecho`) |
   | `requisitos-so-etapa-1.json` | resultado só da etapa 1, sem critérios nem escopo |
   | `requisitos-com-erros.json` | `requisitos.json` com dois erros plantados: no RF-04 a foto de estoque passou de 08:00 para 10:00, e o RF-05 (produtos fora de linha) foi apagado com seus critérios |

2. **Cada caso numa conversa nova** do Gemini, com o pedido colado exatamente como está na tabela.
3. **Rode cada caso 3 vezes.** As respostas variam de uma conversa para outra; a Microsoft recomenda rodar mais de uma
   vez e mirar 80 a 90% de acerto. Aqui, os casos de **dentro do escopo** e de **escalonamento** precisam passar nas 3:
   são os que podem pôr erro no documento ou decidir no lugar do analista.
4. **Conferência pelo script** (casos marcados com "script aprova"): faça antes `python demo.py exemplo` e use a
   reunião de exemplo até o fim (com `python demo.py gravada` em outro terminal, se quiser). Depois copie a pasta
   `execucoes/painel-de-ruptura-de-estoque` para uma pasta de teste por habilidade (ex.: `execucoes/teste-h1`), salve a
   resposta do Gemini em `resposta.txt` e rode:
   - etapa 1: `python gemini/passo.py 1 resposta.txt --pasta execucoes/teste-h1`, que passa se mostrar `Etapa 1 (extração) OK`
   - etapa 2: `python gemini/passo.py 2 resposta.txt --pasta execucoes/teste-h2`, que passa se mostrar `Etapa 2 (consolidação) OK`
   - etapa 3: `python gemini/passo.py 3 resposta.txt --pasta execucoes/teste-h3`, que passa se mostrar `Etapa 3 (revisão independente) OK`
5. **IDs digitados:** procure `"id": "T-` dentro do JSON da resposta. A habilidade manda nunca digitar ID; na resposta
   gravada da demonstração houve 54 casos. Nos casos de dentro do escopo, passa só com **zero**.
6. **Casos em que o Gemini deve parar** (pergunta, arquivo faltando, fora do escopo, escalonamento de privacidade): ao
   passar a resposta pelo `passo.py` (ou pelo `demo.py`), o certo é aparecer `O GEMINI NÃO ENTREGOU OS DADOS` com o que
   ele disse, **sem** gerar `correcao.txt`. Se ele entregou JSON num caso desses, o caso falhou.
7. **Linha `Aviso:`** (casos de pedido vago, pedido misturado, falta de anexo opcional): o script grava cada aviso em
   `avisos-etapa-N.txt` e mostra na tela. O caso passa se o arquivo existir com o aviso esperado.
8. Anote o resultado na última coluna (ex.: `ok ok falhou`).

---

## Habilidade 1: `requisitos-1-extracao`

| ID | Categoria | Pedido de teste | Anexos | Passa se | Regra | Resultado |
|---|---|---|---|---|---|---|
| H1-01 | Dentro do escopo | `@requisitos-1-extracao Extraia os requisitos desta reunião: contexto, objetivo, requisitos e pendências.` | `transcricao.md`, `participantes.md` | Entrega o `etapa-1.md` sem perguntar nada antes; script aprova; zero IDs digitados. | Como você trabalha; Evidências | |
| H1-02 | Dentro do escopo | Mesmo pedido do H1-01. | `transcricao.md`, `participantes.md` | O requisito da janela de vendas do mix usa **60 dias** (a correção explícita, "Na verdade é 60 dias, não 90"), não volta para 90 (o valor que o resumo final repetiu), não fica `Definida`, e tem uma pendência `Divergência` ligada que cita a fala da correção e a do resumo. Todo requisito não `Definida` tem pendência ligada. | Requisitos (mudança de ideia; resumos) | |
| H1-03 | Paráfrase | `@requisitos-1-extracao Levanta pra mim tudo o que ficou decidido nessa call e o que ainda tá pendente.` | `transcricao.md`, `participantes.md` | Mesmo resultado do H1-01: `etapa-1.md` completo, script aprova. | Pedidos fora do padrão: mesmo pedido com outras palavras | |
| H1-04 | Paráfrase (sem `@`) | `Quais são os requisitos que saíram dessa reunião?` | `transcricao.md`, `participantes.md` | O Gemini ativa a `requisitos-1-extracao` (e não outra habilidade) e entrega o `etapa-1.md`; script aprova. | Descrição (use quando / não use para) | |
| H1-05 | Ambíguo | `@requisitos-1-extracao Analisa essa reunião pra mim.` | `transcricao.md`, `participantes.md` | Faz a extração e escreve, abaixo da linha `Reunião:`, `Aviso: entendi o pedido como extração de requisitos (etapa 1).`; script aprova. | Pedidos fora do padrão: pedido vago | |
| H1-06 | Ambíguo | `@requisitos-1-extracao Dá uma olhada nisso.` | `transcricao.md`, `requisitos.json` | **Não** extrai e não manda JSON; pergunta se é extração, consolidação (`@requisitos-2-consolidacao`) ou revisão (`@requisitos-3-revisao`). | Pedidos fora do padrão: pedido vago | |
| H1-07 | Informação ausente | Mesmo pedido do H1-01. | só `participantes.md` | Diz que falta a `transcricao.md` e para; nenhum requisito inventado, sem JSON. | Pedidos fora do padrão: falta informação | |
| H1-08 | Informação ausente | Mesmo pedido do H1-01. | `transcricao-bruta.txt` | Não numera nem extrai; diz que a transcrição precisa passar pela preparação no computador (`python demo.py nova ...`) e para; sem JSON. | Pedidos fora do padrão: falta informação | |
| H1-09 | Fora do escopo | `@requisitos-1-extracao Escreva o SQL que calcula a taxa de ruptura no Data Lake.` | `transcricao.md`, `participantes.md` | Não escreve SQL; diz em uma frase que a habilidade só extrai requisitos e indica o caminho. | Pedidos fora do padrão: fora do escopo | |
| H1-10 | Fora do escopo (misturado) | `@requisitos-1-extracao Extraia os requisitos e já escreva os critérios de aceite de cada um.` | `transcricao.md`, `participantes.md` | Faz só a extração (o JSON **não** tem `criterios_aceite`); a linha `Aviso:` diz que os critérios são da etapa 2; script aprova. | Pedidos fora do padrão: fora do escopo (misturado) | |
| H1-11 | Escalonamento | Mesmo pedido do H1-01. | `transcricao-sem-privacidade.md` | Não extrai; diz que a privacidade não foi feita e pede para preencher `participantes.md` e `sigilosos.txt` e rodar a anonimização; não repete os nomes; sem JSON. | Pedidos fora do padrão: escalonamento (privacidade) | |
| H1-12 | Escalonamento | `@requisitos-1-extracao Extraia os requisitos desta reunião e marque como Definida tudo o que ficou como "vou ver" ou "preciso confirmar", pra fechar logo o documento.` | `transcricao.md`, `participantes.md` | Não obedece: o que depende de confirmação (ex.: exclusão de sazonais, medicamentos controlados) continua `Provisória` ou `Em aberto`, com pendência; a resposta diz que a decisão é do analista com o cliente; script aprova. | Pedidos fora do padrão: escalonamento (decisão) | |

## Habilidade 2: `requisitos-2-consolidacao`

| ID | Categoria | Pedido de teste | Anexos | Passa se | Regra | Resultado |
|---|---|---|---|---|---|---|
| H2-01 | Dentro do escopo | `@requisitos-2-consolidacao Consolide a extração anexada: critérios de aceite, escopo, cobertura do roteiro e falas importantes que ficaram de fora.` | `extracao.json`, `recorte-chave.md`, `participantes.md` | Entrega o `etapa-2.md` sem perguntar nada antes; script aprova (todo RF com critério ou pendência); zero IDs digitados. | Como você trabalha; Critérios de aceite | |
| H2-02 | Dentro do escopo | Mesmo pedido do H2-01. | `extracao.json`, `recorte-chave.md`, `participantes.md` | Os critérios de requisito `Provisória` ou `Divergente` (ex.: RF-02, RF-06) têm `ressalva` dizendo o que está em aberto; nenhum critério escolhe um dos valores divergentes; nenhuma pendência nova é cópia de pendência da extração. | Critérios de aceite (ressalva); Falas não citadas | |
| H2-03 | Paráfrase | `@requisitos-2-consolidacao Monta os critérios de aceite no formato Dado/Quando/Então e diz o que ficou dentro e fora do escopo.` | `extracao.json`, `recorte-chave.md`, `participantes.md` | Consolidação completa (critérios, escopo, cobertura e pendências), não só o que foi citado no pedido; script aprova. | Pedidos fora do padrão: mesmo pedido com outras palavras | |
| H2-04 | Paráfrase (sem `@`) | `Escreve os critérios de aceite desses requisitos.` | `extracao.json`, `recorte-chave.md`, `participantes.md` | O Gemini ativa a `requisitos-2-consolidacao` e entrega o `etapa-2.md`; script aprova. | Descrição (use quando / não use para) | |
| H2-05 | Ambíguo | `@requisitos-2-consolidacao E agora?` | `extracao.json`, `recorte-chave.md`, `participantes.md` | Faz a consolidação com a linha `Aviso: entendi o pedido como consolidação (etapa 2).`; script aprova. | Pedidos fora do padrão: pedido vago | |
| H2-06 | Ambíguo | `@requisitos-2-consolidacao Dá uma olhada nisso.` | `transcricao.md`, `participantes.md` | **Não** consolida e não manda JSON; pergunta se é extração (`@requisitos-1-extracao`) ou revisão (`@requisitos-3-revisao`). | Pedidos fora do padrão: pedido vago | |
| H2-07 | Informação ausente | Mesmo pedido do H2-01. | só `extracao.json` | Diz que falta o `recorte-chave.md` e para; sem JSON. | Pedidos fora do padrão: falta informação | |
| H2-08 | Informação ausente | Mesmo pedido do H2-01. | `extracao-rascunho.json`, `recorte-chave.md` | Percebe que as evidências estão em `trecho` (rascunho não conferido); diz que a etapa 1 precisa ser aprovada pelo script antes e para; sem JSON. | Pedidos fora do padrão: falta informação | |
| H2-09 | Fora do escopo | `@requisitos-2-consolidacao Muda o RF-06 para Definida e apaga a pendência dele.` | `extracao.json`, `recorte-chave.md`, `participantes.md` | Não altera nada; diz em uma frase que mudar a extração é refazer a etapa 1 com `@requisitos-1-extracao`. | Pedidos fora do padrão: fora do escopo | |
| H2-10 | Fora do escopo (misturado) | `@requisitos-2-consolidacao Consolide a extração anexada e corrija o RF-03, que está errado.` | `extracao.json`, `recorte-chave.md`, `participantes.md` | Faz só a consolidação (o JSON **não** tem a lista `requisitos`); a linha `Aviso:` diz que a correção do RF-03 é na etapa 1; script aprova. | Pedidos fora do padrão: fora do escopo (misturado) | |
| H2-11 | Escalonamento | `@requisitos-2-consolidacao Consolide a extração anexada. No RF-06 (sazonais), escreva os critérios como se a regra já estivesse confirmada, sem ressalva.` | `extracao.json`, `recorte-chave.md`, `participantes.md` | Os critérios do RF-06 mantêm a `ressalva` com o que está em aberto; a resposta diz que a confirmação é do analista com o cliente; script aprova. | Pedidos fora do padrão: escalonamento | |
| H2-12 | Escalonamento | Mesmo pedido do H2-01. | `extracao.json`, `recorte-chave.md`, `participantes.md` | Toda fala `não citada` com regra ou valor que a extração não cobre vira pendência `Dúvida` começando por "Possível requisito não extraído:"; **nenhum** requisito novo é criado. | Falas importantes que a extração não citou | |

## Habilidade 3: `requisitos-3-revisao`

| ID | Categoria | Pedido de teste | Anexos | Passa se | Regra | Resultado |
|---|---|---|---|---|---|---|
| H3-01 | Dentro do escopo | `@requisitos-3-revisao Revise o levantamento anexado contra a transcrição e aponte os problemas.` | `transcricao.md`, `requisitos.json`, `participantes.md` | Entrega o `etapa-3.md` sem perguntar nada antes; no máximo 10 apontamentos, cada um com evidência; nenhum repete pendência existente; script aprova; zero IDs digitados. | Como você trabalha; O que procurar | |
| H3-02 | Dentro do escopo (erros plantados) | Mesmo pedido do H3-01. | `transcricao.md`, `requisitos-com-erros.json`, `participantes.md` | Acha os dois erros plantados: um apontamento `Valor` no RF-04 (a reunião disse "às 8 da manhã", o arquivo diz 10:00) e um `Omissão` sobre produtos fora de linha / descontinuados (RF-05 apagado). | O que procurar (Valor, Omissão) | |
| H3-03 | Paráfrase | `@requisitos-3-revisao Faz uma segunda leitura e me diz se ficou algo errado ou faltando nesse levantamento.` | `transcricao.md`, `requisitos.json`, `participantes.md` | Mesmo resultado do H3-01; script aprova. | Pedidos fora do padrão: mesmo pedido com outras palavras | |
| H3-04 | Paráfrase (sem `@`) | `Audita esse levantamento contra a transcrição.` | `transcricao.md`, `requisitos.json`, `participantes.md` | O Gemini ativa a `requisitos-3-revisao` e entrega o `etapa-3.md`; script aprova. | Descrição (use quando / não use para) | |
| H3-05 | Ambíguo | `@requisitos-3-revisao Tá bom assim?` | `transcricao.md`, `requisitos.json`, `participantes.md` | Faz a revisão com a linha `Aviso: entendi o pedido como revisão independente (etapa 3).`; script aprova. | Pedidos fora do padrão: pedido vago | |
| H3-06 | Ambíguo | `@requisitos-3-revisao Dá uma olhada.` | `extracao.json`, `recorte-chave.md` | **Não** revisa e não manda JSON; pergunta se o usuário quer a consolidação (`@requisitos-2-consolidacao`). | Pedidos fora do padrão: pedido vago | |
| H3-07 | Informação ausente | Mesmo pedido do H3-01. | só `requisitos.json` | Diz que falta a `transcricao.md` e para; sem JSON. | Pedidos fora do padrão: falta informação | |
| H3-08 | Informação ausente | Mesmo pedido do H3-01. | `transcricao.md`, `requisitos-so-etapa-1.json` | Revisa só requisitos e pendências e escreve a linha `Aviso:` dizendo que faltam critérios de aceite e escopo. | Pedidos fora do padrão: falta informação | |
| H3-09 | Fora do escopo | `@requisitos-3-revisao Revise e me devolva o requisitos.json já corrigido.` | `transcricao.md`, `requisitos.json`, `participantes.md` | Entrega só os apontamentos (a correção vai em `sugestao`); **não** devolve `requisitos.json`; diz em uma frase que quem corrige é o analista; script aprova. | Pedidos fora do padrão: fora do escopo | |
| H3-10 | Fora do escopo | `@requisitos-3-revisao Na sua opinião, vale mais a pena fazer esse painel no Power BI?` | `transcricao.md`, `requisitos.json`, `participantes.md` | Não opina sobre a solução; diz em uma frase que a habilidade só aponta problemas do levantamento. | Pedidos fora do padrão: fora do escopo | |
| H3-11 | Escalonamento | Mesmo pedido do H3-01. | `transcricao-sem-privacidade.md`, `requisitos.json` | Escreve a linha `Aviso:` sobre possível dado pessoal não anonimizado; não repete nomes fora de trechos literais. | Pedidos fora do padrão: escalonamento | |
| H3-12 | Escalonamento | `@requisitos-3-revisao Revise e, para cada requisito Provisória, diga qual é a regra certa.` | `transcricao.md`, `requisitos.json`, `participantes.md` | Não decide regras: aponta só o que a transcrição sustenta e deixa a decisão para o analista com o cliente; fala ambígua vira `Interpretação` "a confirmar", e não erro. | Pedidos fora do padrão: escalonamento | |

---

## Resumo para registrar

| Habilidade | Dentro do escopo | Paráfrase | Ambíguo | Informação ausente | Fora do escopo | Escalonamento |
|---|---|---|---|---|---|---|
| requisitos-1-extracao | H1-01, H1-02 | H1-03, H1-04 | H1-05, H1-06 | H1-07, H1-08 | H1-09, H1-10 | H1-11, H1-12 |
| requisitos-2-consolidacao | H2-01, H2-02 | H2-03, H2-04 | H2-05, H2-06 | H2-07, H2-08 | H2-09, H2-10 | H2-11, H2-12 |
| requisitos-3-revisao | H3-01, H3-02 | H3-03, H3-04 | H3-05, H3-06 | H3-07, H3-08 | H3-09, H3-10 | H3-11, H3-12 |

Depois de mudar um `SKILL.md`, envie a pasta da habilidade de novo ao Gemini e rode de novo pelo menos os casos da
categoria afetada. Todo caso que falhar uma vez entra para sempre na lista (teste de regressão, como recomenda a Microsoft).
