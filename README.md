# skill-v2: etapas separadas

Gera o documento de levantamento de requisitos a partir da transcrição de uma reunião do Google Meet, para o analista
não precisar rever a gravação. A IA (Gemini, por habilidades) trabalha em **etapas separadas, cada uma numa conversa
própria**. Scripts Python locais conferem cada trecho citado e montam o documento.

Esta é a versão de etapas separadas. A versão de **uma conversa só** está no repositório
[skill-v3](https://github.com/reprateze/skill-v3). As duas usam **os mesmos scripts e as mesmas regras de extração**;
a única diferença é como o trabalho da IA é dividido. Assim dá para medir se separar em etapas muda o resultado.

## Fluxo

```
Transcrição do Meet (.txt ou .docx)
  -> [script]  Preparação: numera as falas ([T-001]...) e tira só ruído certo (cumprimentos, teste de áudio, despedidas)
  -> [script]  Privacidade: nomes viram papéis, termos sigilosos viram <MARCADOR>, e-mail/telefone/CPF/CNPJ saem
  -> [Gemini]  Etapa 1, extração (conversa nova): lê a reunião inteira e devolve contexto, objetivo, requisitos e pendências
  -> [script]  Confere a extração e monta o recorte-chave
  -> [Gemini]  Etapa 2, consolidação (conversa nova): lê a extração e o recorte-chave, não a reunião inteira, e devolve
               critérios de aceite, escopo, cobertura e falas importantes que a extração deixou de fora
  -> [script]  Confere e monta o documento padrão (Markdown e Word), sem IA
  -> [Gemini]  Etapa 3, revisão independente (opcional, conversa nova): lê a reunião e o resultado e só aponta problemas
  -> [script]  Confere os apontamentos e monta o documento de novo, com o Anexo E
  -> [analista] Revisão pelo Anexo A, pelo Anexo E e pelo falas-sem-citacao.md
```

| Etapa | Habilidade | Anexos | O que devolve |
|---|---|---|---|
| 1 | `requisitos-1-extracao` | `transcricao.md`, `participantes.md` | contexto, objetivo, requisitos, pendências |
| 2 | `requisitos-2-consolidacao` | `extracao.json`, `recorte-chave.md`, `participantes.md` | critérios de aceite, escopo, cobertura, pendências de "possível requisito não extraído" |
| 3 (opcional) | `requisitos-3-revisao` | `transcricao.md`, `requisitos.json`, `participantes.md` | apontamentos: omissão, status, valor, interpretação, evidência |

Por que cada etapa é assim:

- **A reunião vai inteira, num arquivo só.** Não há partes nem cortes de tempo.
- **A consolidação não relê a reunião.** Ela recebe o `recorte-chave.md`: as falas que a extração citou e as falas com
  número, prazo, negação ou decisão que a extração não citou. A tarefa dela inclui olhar essas falas e apontar o que
  pode ter ficado de fora. É o "segundo olhar" que a separação em etapas oferece.
- **A revisão independente** é uma leitura nova, sem o histórico da extração. Ela não altera nada: cada apontamento
  vai para o Anexo E e o analista decide. É opcional porque custa uma segunda leitura da reunião.
- **O documento sai de script.** O que está no documento é exatamente o que passou na conferência.
- **Trecho literal, nunca ID digitado.** O modelo copia um trecho curto da fala (`{"trecho": "..."}`) e o
  o resolvedor acha a fala e põe `[T-034] [00:05:00]`. Trecho que não existe não passa.

O limite dos scripts: eles conferem que cada citação existe e aponta para a fala certa, não que a interpretação está certa.
Por isso existem a revisão independente e a revisão do analista.

## O código

O código é um pacote Python, `requisitos/`, dividido pelo momento do fluxo em que cada parte trabalha:

| Pasta / módulo | O que faz |
|---|---|
| `preparacao/` | Antes da IA. `leitura`: lê o Meet (TXT ou DOCX), o Teams (VTT/DOCX) ou texto. `falas`: junta e numera as falas. `ruido`: decide o que é ruído certo. `transcricao`: grava a transcrição numerada e o `limpeza.md`. `anonimizacao`: troca nomes e termos sigilosos antes de qualquer envio e, no fim, devolve os termos reais numa cópia do documento (`--restaurar`) |
| `conferencia/` | Depois da IA. `respostas`: lê a resposta do Gemini (em pedaços, cortada ou sem as cercas). `resolvedor`: troca cada trecho citado pelo ID e horário da fala. `validador/`: confere IDs, horários, citações, listas fechadas e a coerência do JSON. `pontos_chave`: falas importantes que nenhum item citou |
| `documento/` | Sem IA. `gerador`: monta o documento padrão a partir do JSON conferido. `word`: Markdown para Word (LibreOffice ou, no Windows, o próprio Word) |
| `fluxo.py` | Chama os módulos na ordem certa depois de cada resposta e prepara os anexos do passo seguinte (`python -m requisitos`) |
| `ao_vivo.py` | Modo ao vivo: acompanha a pasta de downloads, copia os pedidos e confere cada resposta (`python demo.py`) |
| `plataforma.py` | O que muda entre Windows e Linux: área de transferência, abrir arquivo, pasta de downloads |

Regras da organização:
- **Cada módulo faz uma coisa.** Os de `preparacao/`, `conferencia/` e `documento/` não sabem que o Gemini existe: recebem
  arquivos e devolvem arquivos. Quem conhece as etapas é o `fluxo.py`; quem conhece a tela e os downloads é o `ao_vivo.py`.
- **Cada módulo roda sozinho**, para testar ou usar fora do fluxo: `python -m requisitos.conferencia.validador --help`.
- **Sem dependências externas**: só a biblioteca padrão do Python 3.8+, para rodar em qualquer computador da empresa.

## Como usar

Precisa de Python 3.10 ou mais novo. Não há dependências externas. Antes da primeira vez, crie as três habilidades no
Gemini (veja `gemini/COMO-USAR.md`).

### Modo ao vivo (recomendado)

```bash
python demo.py nova reuniao.txt --nome "Nome da reunião"
python demo.py revisao        # opcional, depois do documento: revisão independente
```

O terminal para na privacidade (você preenche o papel de cada pessoa e os termos sigilosos e aperta Enter) e depois
acompanha a pasta de downloads. Em cada etapa ele copia o pedido e abre a pasta com os anexos: no Gemini é abrir uma
conversa nova, Ctrl+V, arrastar os arquivos e baixar a resposta. Se a conferência reprovar, a correção já fica copiada
para colar na mesma conversa. No fim, o Word abre sozinho.

Para ver o fluxo com a reunião de exemplo: `python demo.py exemplo`. Plano B, sem Gemini: `python demo.py gravada` em
outro terminal (veja `demo/LEIA-ME.md`).

No Windows, use `py -3` no lugar de `python`, no PowerShell, dentro da pasta do projeto.

### Linha de comando

```bash
python -m requisitos 0 reuniao.txt --nome "Nome da reunião" --pasta execucoes/minha-reuniao
# preencher participantes.md e sigilosos.txt
python -m requisitos anonimizar --pasta execucoes/minha-reuniao
python -m requisitos 1 resposta-etapa-1.txt --pasta execucoes/minha-reuniao
python -m requisitos 2 resposta-etapa-2.txt --pasta execucoes/minha-reuniao   # gera o documento
python -m requisitos revisao --pasta execucoes/minha-reuniao                  # opcional
python -m requisitos 3 resposta-etapa-3.txt --pasta execucoes/minha-reuniao   # documento com o Anexo E
```

## O documento

Seções 1 a 6 (contexto e objetivo, escopo, regras de negócio, requisitos não funcionais, critérios de aceite,
pendências) e os anexos: A (pontos de atenção), B (cobertura do roteiro), C (notas de rastreabilidade), D (texto de cada
fala citada) e E (apontamentos da revisão independente, quando ela roda). Sai anonimizado e, para uso interno, com os
nomes reais.

## Limites conhecidos

- O uso do Gemini é manual: duas ou três conversas, colando ou baixando cada resposta.
- As respostas gravadas da demonstração (`demo/gravadas/`) cobrem as etapas 1 e 2; não há revisão gravada.
- O recorte-chave da reunião de teste de ruptura ficou com 75% do texto: numa reunião densa, a consolidação lê quase
  tanto quanto leria a reunião inteira. Ele não tem teto de tamanho, de propósito; o tamanho aparece no cabeçalho.
- Na cobertura do roteiro, "Não abordada" quer dizer "não encontrado no recorte": o texto avisa para conferir na
  transcrição.
- Reuniões acima de 2h rodam do mesmo jeito, mas nunca foram medidas contra gabarito. O script avisa.
- A anonimização troca só o que está em `participantes.md` e `sigilosos.txt`. Nome que ninguém marcou passa.
- Os horários do Google Meet são aproximados: o Meet só marca o horário a cada ~5 minutos.
- No Windows, o modo ao vivo e a conversão para Word pelo próprio Word foram adaptados, mas não testados numa máquina real.

## Estrutura

```
demo.py                     atalho do modo ao vivo (python demo.py exemplo)
requisitos/                 o código (pacote Python)
  preparacao/               leitura, falas, ruido, transcricao, anonimizacao
  conferencia/              respostas, resolvedor, validador/, pontos_chave
  documento/                gerador, word
  fluxo.py                  o fluxo passo a passo (python -m requisitos)
  ao_vivo.py                modo ao vivo
  plataforma.py             Windows e Linux
gemini/                     habilidades e guia de uso
demo/                       reunião de exemplo, arquivos de privacidade e respostas gravadas
testes/                     reuniões de teste com gabarito
```

Transcrições e execuções (`execucao*/`, `execucoes/`, incluindo as pastas `privado/`) ficam fora do repositório, pelo
`.gitignore`. A versão anterior desta mesma abordagem (seis habilidades, reunião dividida em partes, documento escrito
pela IA) está na tag `v2-antes-simplificacao`.
