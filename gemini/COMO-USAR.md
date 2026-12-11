# Como usar com o Gemini

O fluxo usa três habilidades, uma por etapa, cada uma numa conversa nova. Os scripts rodam no seu computador, entre uma
etapa e outra.

## 1. Criar as habilidades (uma vez)

No Gemini: Habilidades, Criar, Enviar, e escolha cada pasta de `gemini/habilidades/`:

- `requisitos-1-extracao`
- `requisitos-2-consolidacao`
- `requisitos-3-revisao` (obrigatória)

Se você tinha as seis habilidades da versão anterior (`requisitos-1-preparacao` até `requisitos-4-documento`) ou a
`requisitos-extracao` do skill-v3, desative as que não for usar, para o Gemini não escolher uma delas por engano.
Use o modelo mais forte disponível (Pro, com raciocínio). Mudou um `SKILL.md`? Envie a pasta de novo.

## 2. Rodar uma reunião

O jeito mais simples é o modo ao vivo (`python demo.py nova reuniao.txt --nome "..."`): ele copia cada pedido, abre a
pasta dos anexos e confere cada arquivo baixado. Na mão, os passos são estes:

| Passo | Onde | O que fazer |
|---|---|---|
| Preparação | terminal | `python gemini/passo.py 0 reuniao.txt --nome "Nome da reunião"` (se tiver roteiro, salve como `execucao-gemini/roteiro.md` antes) |
| Privacidade | você | Preencha `participantes.md` (papel de cada pessoa) e `sigilosos.txt`; depois `python gemini/passo.py anonimizar` |
| Etapa 1 | Gemini, conversa nova | Anexe os arquivos de `enviar/` e peça: `@requisitos-1-extracao Extraia os requisitos desta reunião: contexto, objetivo, requisitos e pendências.` Depois: `python gemini/passo.py 1 resposta.txt` |
| Etapa 2 | Gemini, conversa nova | Anexe os arquivos de `enviar/` (agora `extracao.json` e `recorte-chave.md`) e peça: `@requisitos-2-consolidacao Consolide a extração anexada: critérios de aceite, escopo, cobertura do roteiro e falas importantes que ficaram de fora.` Depois: `python gemini/passo.py 2 resposta.txt` (já prepara a revisão) |
| Etapa 3 (obrigatória) | Gemini, conversa nova | Anexe os arquivos de `enviar/` (agora `transcricao.md`, `requisitos.json` e `participantes.md`) e peça: `@requisitos-3-revisao Revise o levantamento anexado contra a transcrição e aponte os problemas.` Depois: `python gemini/passo.py 3 resposta.txt` (gera o documento, com o Anexo E) |

Dicas que vieram dos testes:

- Chame a habilidade com `@` no pedido. Sem o `@`, o Gemini pode não ativá-la ou escolher outra.
- Cole o pedido com Ctrl+V em vez de digitar.
- Antes de uma demonstração, limpe a pasta Downloads.

## Quando der erro

O `passo.py` grava `correcao.txt` e já copia o texto. Cole na **mesma conversa** daquela etapa, pegue a nova resposta e
rode o mesmo comando de novo. Esse ciclo é normal: é a conferência fazendo o papel de trava.

Refazer uma etapa invalida as seguintes: elas vão para `rascunhos/substituidos` e precisam ser feitas de novo.

## Resposta longa

As habilidades pedem que o Gemini divida uma resposta longa em vários blocos de código, cada um um JSON completo. O script
junta sozinho. Se ainda assim ele escrever `CONTINUA`, diga "continue" e passe todos os pedaços:
`python gemini/passo.py 1 r1.txt r2.txt`.

`python gemini/passo.py status` mostra em que passo você está.

Quando o Gemini **não entrega os dados** (pergunta qual etapa você quer, avisa que falta um arquivo, recusa um pedido
fora do escopo ou pede a anonimização), o script mostra o que ele disse e **não** gera correção: leia e responda na mesma
conversa. Quando ele entrega, mas assumiu algo (linha `Aviso:` na resposta), o aviso aparece na tela e fica em
`avisos-etapa-N.txt`. Os casos de teste dessas situações estão em `testes/habilidades/CASOS-DE-TESTE.md`.
