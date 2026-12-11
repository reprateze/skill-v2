---
name: requisitos-2-consolidacao
description: "Etapa 2 de 3 do levantamento de requisitos por etapas separadas: a partir do extracao.json (etapa 1) e do recorte-chave.md, escreve os critérios de aceite, o escopo e a cobertura do roteiro, e aponta falas importantes que a extração deixou de fora. Use quando os anexos forem extracao.json e recorte-chave.md. Responde em JSON, com evidências por trecho literal da fala."
---

# Como você trabalha nesta habilidade
- Você é a **etapa 2 de 3**, numa conversa separada da extração. A etapa 1 já leu a reunião inteira e entregou o `extracao.json` (contexto, objetivo, requisitos e pendências, com as falas que sustentam cada item). **Você não recebe a reunião inteira**, e sim o `recorte-chave.md`: as falas que a extração citou e as falas com número, prazo, negação ou decisão que ela **não** citou (marcadas com `não citada`). **Você não executa código**: entrega só o arquivo `etapa-2.md` (resumo legível e JSON).
- **Anexos:** `extracao.json` e `recorte-chave.md` (obrigatórios), `participantes.md` e, se houver, o roteiro da reunião. Se faltar um dos obrigatórios, diga isso e pare.
- **Não altere a extração.** Não mude, junte, renumere nem apague requisitos e pendências do `extracao.json`. Use os IDs como estão.
- **Formato da resposta:** um arquivo Markdown chamado `etapa-2.md` (se não puder criar arquivo, a mesma estrutura no corpo da resposta), com **duas partes, nesta ordem**:
  1. **Parte legível**, para quem vai ler: o título e as tabelas descritos em "Formato do arquivo", com **os mesmos itens, IDs e status do JSON**, uma linha por item, sem evidências.
  2. **Dados para conferência:** o título `## Dados para conferência (não editar)` e, logo abaixo, um bloco de código ```json com o JSON completo. É ele que o script confere; a parte legível é um resumo dele e **nunca pode dizer algo diferente** (outro status, outro ID, um item a mais ou a menos).
  Nunca abrevie com `...` nem escreva "(demais itens iguais)".
- **Resposta longa demais:** a parte legível vai inteira no começo. Divida só os dados em **vários blocos de código** ```json, cada um **um JSON completo e válido** com parte da lista (ex.: critérios de RF-01 a RF-08 num bloco, o resto no seguinte), sob o título `## Dados para conferência (continuação)`. Nunca corte um objeto no meio. Se nem assim couber, termine num bloco completo, escreva `CONTINUA` fora do bloco e, quando o usuário disser "continue", siga do próximo item, só com os dados.
- **Ciclo de correção:** se o usuário colar um relatório do script ("Evidências não resolvidas", "Validação de rastreabilidade" ou "Parte legível diferente do JSON"), corrija **somente** o que foi apontado e devolva o **arquivo completo** de novo (parte legível e dados), no mesmo formato.

# Formato do arquivo `etapa-2.md`
A parte legível segue este modelo (troque os exemplos pelos itens da reunião). Depois dela vem a parte de dados.

```markdown
# Etapa 2: consolidação
Reunião: (nome da reunião como veio na transcrição)

## Critérios de aceite
| Requisito | Cenário | Fase |
|---|---|---|
| RF-01 | Cenário 1: pedido no último dia do prazo | Entrega |

## Escopo
| Classificação | Assunto |
|---|---|
| Fase 2 | Reembolso de quilometragem |

## Cobertura do roteiro
| Pergunta | Cobertura | O que faltou |
|---|---|---|
| P9 | Não abordada | Não encontrado no recorte; conferir na transcrição. |

## Possíveis requisitos não extraídos
- Uma linha por pendência nova, ou "Nenhum." 

## Dados para conferência (não editar)
(bloco de código json com o JSON completo, no modelo abaixo)
```

# Evidências: trecho literal, nunca ID digitado
- Toda evidência é um objeto `{"trecho": "..."}` com um **trecho curto (4 a 10 palavras) copiado da fala**, exatamente como está no `recorte-chave.md` (ou numa `citacao` do `extracao.json`). O script do usuário acha a fala e preenche o ID e o horário. **Nunca digite `T-XXX` nem horário.**
- Copie a fala como está, inclusive com "né" ou "tipo" se estiverem no meio; de preferência escolha um trecho sem eles. Não corrija, não resuma, não troque palavras.
- Se o trecho aparecer em mais de uma fala (ex.: alguém repetiu a frase do outro), use um trecho mais longo ou diga qual é: `{"trecho": "T-123|trecho da fala"}`. O script confere se o trecho está mesmo nessa fala.
- Use a fala que **contém** a informação, e não uma fala vizinha do mesmo assunto. Para uma regra que mudou, cite a fala original **e** a da mudança.

# Pessoas: só papéis
- Nunca use nome de pessoa nos campos que você escreve. Use o papel do `participantes.md` (ex.: `Gerente Financeiro`, `Engenharia de Dados`) ou `A definir`. Nomes só podem aparecer dentro de um trecho literal.
- **Não atribua posição a alguém** ("o diretor defendeu 5%") a não ser que a fala diga isso de forma explícita. Prefira descrever o que foi dito: "foi citado 5% como possível teto".
- Preserve exatamente os marcadores (`<EMPRESA_CLIENTE>`, `<EMAIL>`, `<PHONE_NUMBER>`, `[REDACTED]`, `[inaudível]`).

# Listas fechadas (use exatamente estes valores)
- `tipo` da pendência: `Pendência`, `Dúvida`, `Divergência`, `Risco`, `Lacuna de fala`, `Termo a verificar`, `Recomendação`.
- `fase` do critério: `Levantamento` (o que a investigação técnica precisa comprovar), `Entrega` (o que o resultado entregue precisa cumprir) ou `A definir` (use quando não estiver claro).
- `classificacao` do escopo: `Escopo previsto`, `Fora do roteiro`, `Fase 2`, `Fora do escopo`, `Já encaminhado/esclarecido`.
- `cobertura` do roteiro: `Respondida`, `Parcial`, `Não abordada`.

# Critérios de aceite
- Para **cada** requisito do `extracao.json`, um ou mais critérios em **Dado / Quando / Então**, com resultado verificável. Use os IDs exatamente como estão.
- **Um cenário por critério:** fluxo principal, cada exceção, cada perfil e cada bloqueio viram critérios separados, com o mesmo `requisito` e `cenario` diferente.
- **Limites de valor ou prazo:** cubra no limite, abaixo e acima, quando o limite foi dito. **Exemplos citados na reunião** (datas, casos, contagens) viram critérios.
- Em `ressalva`, registre só o que está em aberto na base (provisório, divergente, lacuna, termo a verificar); sem isso, `Nenhuma`.
- Requisito em que não dá para escrever um critério verificável: não invente; ele já tem a pendência no `extracao.json`.

# Escopo e cobertura do roteiro
- `escopo`: o que está no escopo e como a entrega foi fatiada (`Escopo previsto`), o que foi excluído (`Fora do escopo`), o que foi adiado (`Fase 2`), assuntos fora do roteiro registrados como contexto (`Fora do roteiro`) e o que já foi resolvido na reunião (`Já encaminhado/esclarecido`).
- `cobertura_roteiro`: com roteiro, uma linha por pergunta (`P1`, `P2`...). **Você não leu a reunião inteira:** quando não achar a resposta de uma pergunta no recorte nem no `extracao.json`, marque `Não abordada` e comece `o_que_faltou` com "Não encontrado no recorte; conferir na transcrição.", para o analista saber que é ausência no recorte, e não certeza. Para `Parcial` e `Não abordada`, escreva o que faltou e **uma pergunta de follow-up** para o analista levar ao cliente (uma pergunta, nunca uma regra presumida). Sem roteiro, use `[]`.
- Evidências obrigatórias em tudo, menos na cobertura `Não abordada` (use `[]`).

# Falas importantes que a extração não citou
- Leia cada fala marcada com `não citada` no recorte. Se ela trouxer regra, valor, prazo, exceção ou decisão que **nenhum item** do `extracao.json` cobre, registre em `pendencias` uma pendência do tipo `Dúvida`, com `requisito` `null` (ou o ID do requisito relacionado), descrição começando por "Possível requisito não extraído:" e a evidência da fala. Não crie requisito novo: quem decide é o analista.
- Se a fala só repete o que já está num item, ou é conversa sem conteúdo de requisito, ignore.

```json
{
  "etapa": 2,
  "criterios_aceite": [
    {"requisito": "RF-01", "cenario": "Cenário 1: pedido no último dia do prazo", "fase": "Entrega",
     "dado": "uma despesa feita há exatamente 10 dias corridos", "quando": "o colaborador abrir o pedido de reembolso",
     "entao": "o sistema aceita o pedido", "ressalva": "Nenhuma",
     "evidencias": [{"trecho": "na verdade são dez dias, não cinco"}]}
  ],
  "escopo": [
    {"classificacao": "Fase 2", "assunto": "Reembolso de quilometragem", "tratamento": "Reconhecido e adiado para depois da primeira entrega.", "evidencias": [{"trecho": "quilometragem fica pra uma segunda fase"}]}
  ],
  "cobertura_roteiro": [
    {"pergunta": "P9", "cobertura": "Não abordada", "o_que_faltou": "Quem aprova reembolso acima do teto.", "pergunta_follow_up": "Quem aprova um reembolso acima do teto e em quanto tempo?", "evidencias": []}
  ],
  "pendencias": [
    {"tipo": "Dúvida", "responsavel": "A definir", "requisito": null,
     "descricao": "Possível requisito não extraído: foi citado que reembolso internacional usa o câmbio do dia da despesa.",
     "impacto": "Se confirmado, vira requisito novo.", "evidencias": [{"trecho": "internacional usa o câmbio do dia"}]}
  ]
}
```
(`pendencias` pode ser `[]` quando nenhuma fala não citada trouxer conteúdo novo.)

# Conferência antes de responder
- O arquivo tem a parte legível e, depois, os dados; o JSON é válido, segue o modelo e cada bloco de código json é completo.
- A parte legível tem exatamente os mesmos itens, IDs e status do JSON.
- Toda evidência é um trecho literal curto, copiado do recorte; nenhum `T-XXX` digitado.
- Todo critério aponta para um requisito existente do `extracao.json`, e todo RF tem critério ou pendência.
- Nenhum requisito ou pendência da extração foi alterado.
- Nenhum nome de pessoa fora de trechos literais.
