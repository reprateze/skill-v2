# skill-v2

Gera o documento de levantamento de requisitos a partir da transcrição de uma reunião (Google Meet ou Teams).
Quem extrai as regras é um modelo de linguagem (hoje o Gemini, com habilidades). Quem confere são scripts Python locais.

É a segunda versão do [Skills-Task](https://github.com/reprateze/skill). Mudou em três pontos:

- **Nada vai para o Gemini com nome real.** Antes da primeira etapa, o `anonimizar.py` troca o nome de cada participante pelo
  papel dele, troca os termos sigilosos (empresa, cliente, pessoa de fora) por marcadores como `<EMPRESA_CLIENTE>` e tira e-mail,
  telefone, CPF e CNPJ. Os originais ficam em `privado/`, que nunca é anexado. No fim sai também uma versão do documento com os
  termos reais, para uso interno.
- **Só a extração lê a reunião inteira.** Ela roda numa conversa só e já liga as correções feitas muito depois (a antiga etapa 2.5).
  Reunião acima de ~2h ainda vai por partes, com a 2.5.
- **As etapas 3 e 4 leem só um recorte.** O `buscar_pontos_chave.py` monta o `recorte-chave.md` com as falas que a extração citou
  e com as falas que têm número, prazo, negação ou decisão mas que ninguém citou. A etapa 3 precisa dar destino a cada uma delas
  (virar item ou ir para `pontos_descartados` com o motivo), e o script confere.

O ponto central é a rastreabilidade. O modelo nunca escreve o ID de uma fala: ele copia o trecho literal entre `{{ }}`.
O `resolver_evidencias.py` procura esse trecho na transcrição e troca por `[T-034] [00:05:00]`. Se o trecho não existe, a etapa
é reprovada e sai uma mensagem de correção para devolver ao modelo. Assim, toda regra do documento final aponta para uma fala real.

## Etapas

| # | Quem faz | O que faz |
|---|---|---|
| 0 | script | `preparar_blocos.py` numera as falas (`[T-001]`, horário, falante) e divide a reunião em partes de ~20 min; sugere os termos sigilosos em `sigilosos.txt` |
| 🔒 | analista + script | Privacidade: o analista preenche o papel de cada participante e marca os termos sigilosos; o `anonimizar.py` troca tudo |
| 1 | Gemini | Preparação: tira ruído sem mudar o sentido, marca termos duvidosos com `[VERIFICAR]` |
| ✓ | analista | Checkpoint: confirma os termos marcados |
| 2 | Gemini | Extração da reunião inteira: regras, mudanças de ideia, dúvidas e cenários de teste (reunião longa: por parte + 2.5) |
| ✂ | script | `buscar_pontos_chave.py` monta o recorte-chave |
| 3 | Gemini | Consolidação em JSON a partir do recorte: requisitos, critérios de aceite, pendências e destino dos pontos-chave |
| 4 | Gemini | Documento padrão em Markdown, convertido para Word (anonimizado e com os nomes reais) |

Depois de cada etapa do Gemini rodam o resolvedor e o `validar_rastreabilidade.py`, que confere IDs, horários, números,
negações, citações literais e se alguma evidência se perdeu entre uma etapa e a seguinte.

As instruções de cada etapa estão nos arquivos `skill-*.txt` (fonte única). O `gemini/gerar_habilidades.py` gera a partir
deles as habilidades do Gemini em `gemini/habilidades/`.

## Os scripts

O fluxo depende de três scripts. Os outros são a forma de usá-los com o Gemini.

| Script | Papel | Sem ele |
|---|---|---|
| `preparar_blocos.py` | Numera as falas e divide a reunião em partes | não existe `[T-034]`, então as evidências não têm onde se apoiar |
| `resolver_evidencias.py` | Troca `{{trecho}}` por ID e horário | o documento sai com `{{...}}` no lugar das referências e o fluxo não fecha |
| `validar_rastreabilidade.py` | Confere a cadeia inteira | o fluxo roda, mas não há como saber se algo foi inventado ou perdido sem reler a reunião |

Os dois primeiros são necessários para o fluxo funcionar; o validador é necessário para confiar no resultado.

Os de apoio:

- `anonimizar.py` faz a etapa de privacidade e, no fim, devolve os termos reais (`--restaurar`);
- `buscar_pontos_chave.py` monta o recorte-chave e confere os pontos-chave na etapa 3 (`--conferir`);
- `demo.py` acompanha a análise no terminal, abre os arquivos e copia o pedido de cada etapa;
- `gemini/passo.py` chama os três na ordem certa entre as etapas do Gemini e monta as pastas com o que anexar;
- `painel/painel.py` é a interface no navegador por cima do `passo.py` (ainda do fluxo antigo, veja os limites);
- `exportar_docx.py` converte o documento final para Word;
- `gemini/gerar_habilidades.py` regera as habilidades do Gemini quando um `skill-*.txt` muda.

Se o fluxo passar a rodar em outro modelo, ou automatizado por API, os três principais continuam iguais e só a camada de apoio muda.

### Por que scripts, e não só a IA

O modelo é bom em interpretar: perceber que uma fala é uma regra, que duas pessoas discordam, que algo dito 20 minutos depois
corrige o que veio antes. Numerar, procurar texto exato, contar e comparar listas longas sem esquecer nada é trabalho para código.

Pedir à IA o número da fala é pedir que ela invente um número plausível; copiar a frase é fácil para ela, e achar essa frase
no texto é trivial para o script. Pedir que ela revise o próprio trabalho repete os pontos cegos de quem escreveu, enquanto o
validador confere as 156 evidências da reunião de teste em um segundo, sempre do mesmo jeito. Nos testes ele pegou 7 de 7 erros
plantados na preparação e 13 de 13 nas etapas seguintes, inclusive um "não" apagado de uma regra.

O limite: os scripts conferem forma e literalidade, não sentido. Se o modelo resumir uma regra com o sentido trocado mas citar a
fala certa, a citação passa. Por isso existem o checkpoint do analista e o Anexo A do documento.

## Como usar

Precisa de Python 3.10 ou mais novo. Não há dependências externas.

### Modo ao vivo no terminal (recomendado)

```bash
python demo.py nova reuniao.txt --nome "Nome da reunião"
```

Ele cria a análise em `execucoes/`, para na etapa de privacidade e depois acompanha a pasta de downloads: cada resposta do
Gemini baixada é conferida na hora. Se parar com Ctrl+C, `python demo.py` volta de onde estava.

No Windows, rode no PowerShell, dentro da pasta do projeto:

```powershell
py -3 demo.py nova testes\forca-de-vendas\forca-de-vendas.docx --nome "Nome da reunião"
py -3 demo.py          # volta para a análise atual
```

Copiar, colar e abrir arquivos usam o PowerShell, que já vem no Windows. Se a pasta Downloads
estiver em outro lugar, o script lê o caminho configurado no Windows; para forçar uma pasta, defina a variável `DEMO_DOWNLOADS`.

### Painel no navegador

No Windows, dois cliques em `Iniciar-Painel.bat`; no Linux, `./iniciar-painel.sh`.
O painel abre em `http://127.0.0.1:8765` e só escuta na própria máquina. Em cada etapa ele mostra qual habilidade chamar,
quais arquivos anexar no Gemini e o pedido para colar; depois recebe a resposta e mostra se passou na conferência.
O passo a passo está em [`painel/LEIA-ME.md`](painel/LEIA-ME.md).

Para ver o fluxo sem usar o Gemini, crie uma análise com a reunião de exemplo: cada etapa ganha um botão que usa respostas
reais gravadas do Gemini, e o fluxo completo roda em cerca de 2 minutos.

### Linha de comando

O painel chama o `gemini/passo.py`, que também pode ser usado direto:

```bash
python gemini/passo.py 0 reuniao.txt --nome "Nome da reunião" --pasta execucoes/minha-reuniao
# preencher participantes.md e sigilosos.txt
python gemini/passo.py anonimizar --pasta execucoes/minha-reuniao
python gemini/passo.py 1 01 resposta-do-gemini.md --pasta execucoes/minha-reuniao
python gemini/passo.py checkpoint --pasta execucoes/minha-reuniao
python gemini/passo.py 2 resposta-do-gemini.md --pasta execucoes/minha-reuniao
# ... etapas 3 e 4
```

O `.docx` final é gerado pelo `exportar_docx.py` com o LibreOffice ou, no Windows sem LibreOffice, pelo próprio Word.

## Resultado do teste

Os números abaixo são da primeira versão. O fluxo novo foi testado só localmente, reaproveitando as respostas do Gemini da reunião
`testes/forca-de-vendas/` (1h27, 377 falas): passou de ponta a ponta sem erro e nenhum nome real chegou aos arquivos de envio.
Nessa reunião o recorte-chave ficou com ~78% do texto, porque quase tudo nela é sobre requisitos. Falta rodar no Gemini e
comparar com o gabarito.

### Primeira versão

A reunião de teste está em `testes/reuniao-ruptura/`: fictícia, 37 minutos, 122 falas, 7 pessoas (duas dividindo o microfone
da sala) e armadilhas plantadas, como uma correção feita 20 minutos depois, um resumo final com o número errado, uma decisão
sem consenso e uma fala cortada por queda de conexão. O `GABARITO.md` foi escrito antes da execução e lista 46 itens esperados
e o que conta como invenção.

Rodando as etapas 0 a 4 no Gemini (dezembro de 2026):

- 46 de 46 itens do gabarito chegaram ao documento final;
- nenhuma invenção: nenhuma regra em aberto foi dada como decidida e nenhum número desconhecido foi preenchido;
- 156 evidências ligadas a falas, nenhuma perdida entre etapas, sem nenhuma volta de correção.

Ficou um desvio: uma regra com duas posições opostas saiu como "Em aberto" em vez de "Divergente".

## Limites conhecidos

- O teste usou uma reunião fictícia, com gabarito escrito por mim. Ainda falta medir com reunião real e longa, comparando
  com um documento feito à mão.
- O uso do Gemini é manual: uma conversa por etapa.
- A anonimização troca só o que está em `participantes.md` e `sigilosos.txt`. Nome que ninguém marcou passa; confira as sugestões.
- O painel no navegador ainda segue o fluxo antigo (sem privacidade e sem recorte); use o `demo.py`. O `gemini/COMO-USAR.md` também
  está desatualizado.
- Nada foi testado ainda num Windows de verdade: o modo ao vivo foi adaptado (PowerShell para copiar e colar, `msvcrt` para o
  Enter), mas só rodou no Linux. A conversão para Word pelo Word via PowerShell também nunca rodou.

## Estrutura

```
preparar_blocos.py          etapa 0
anonimizar.py               privacidade (e devolução dos termos reais no fim)
buscar_pontos_chave.py      recorte-chave entre as etapas 2 e 3
demo.py                     modo ao vivo no terminal
sistema.py                  o que muda entre Windows e Linux (área de transferência, abrir arquivo, Enter)
resolver_evidencias.py      troca {{trecho}} por [T-XXX] [horário]
validar_rastreabilidade.py  confere a cadeia inteira
exportar_docx.py            Markdown -> Word
skill-*.txt                 instruções de cada etapa (fonte única)
gemini/                     habilidades geradas, passo.py e guia
painel/                     painel local e dados da demonstração
testes/reuniao-ruptura/     reunião de teste, gerador e gabarito
testes/forca-de-vendas/     reunião de teste maior (1h27) e gabarito
```

Transcrições e execuções (`execucao*/`, `execucoes/`, incluindo as pastas `privado/`) ficam fora do repositório, pelo `.gitignore`.
