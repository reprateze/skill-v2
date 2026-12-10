#!/usr/bin/env python3
"""
gerar_habilidades.py — gera as 5 habilidades (skills, padrão SKILL.md) do Gemini a partir das skills originais (skill-*.txt).

As skills originais continuam sendo a fonte única: edite o skill-*.txt e rode este script de novo.
O que muda na versão Gemini:
  - o Gemini NÃO executa código: as instruções "rode python scripts/..." viram "o usuário roda no computador dele";
  - as evidências são SEMPRE escritas como trecho literal ({{...}} / {"trecho": ...}): o resolvedor roda localmente;
  - entra um bloco "Como você trabalha nesta habilidade" (anexos, ciclo de correção, formato da resposta);
  - a Skill 1 processa uma parte por mensagem (o passo.py junta as partes).

Se um trecho que o script precisa adaptar não existir mais na skill, ele para com erro (não gera habilidade quebrada).

Uso:  python gemini/gerar_habilidades.py
      grava gemini/habilidades/<nome>/SKILL.md; envie cada pasta em Gemini > Habilidades > Criar > Enviar.
      O mesmo SKILL.md também serve como skill do Claude.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = Path(__file__).resolve().parent

# arquivo da skill -> (nome da habilidade em kebab-case, rótulo, entradas a anexar, arquivos da resposta)
GEMS = [
    ("skill-preparacao.txt", "requisitos-1-preparacao", "Requisitos 1 · Preparação",
     "`parte-NN.md` (uma parte por mensagem; opcional: roteiro e glossário)",
     ["transcricao-preparada-parte-NN.md", "relatorio-preparacao-parte-NN.md"]),
    ("skill-extracao.txt", "requisitos-2-extracao-partes", "Requisitos 2 · Extração por parte",
     "`transcricao-preparada-parte-NN.md`, `relatorio-preparacao.md`, `participantes.md` e o roteiro",
     ["extracao-parte-NN.md"]),
    ("skill-reconciliacao.txt", "requisitos-2-5-reconciliacao", "Requisitos 2.5 · Reconciliação",
     "todas as `extracao-parte-NN.md`, `transcricao-preparada.md`, `relatorio-preparacao.md`, `participantes.md` e o roteiro",
     ["extracao-reconciliada.md"]),
    ("skill-consolidacao-criterios-de-aceite.txt", "requisitos-3-consolidacao", "Requisitos 3 · Consolidação",
     "`extracao-reconciliada.md`, `recorte-chave.md`, `relatorio-preparacao.md`, `participantes.md` e o roteiro",
     ["consolidacao.json"]),
    ("skill-estruturar-doc.txt", "requisitos-4-documento", "Requisitos 4 · Documento padrão",
     "`consolidacao.json`, `recorte-chave.md` e `participantes.md`",
     ["levantamento-requisitos.md"]),
]

# Gatilho da descrição: o Gemini escolhe a habilidade pela descrição, então cada uma diz
# QUANDO usar (pelo tipo de anexo e pelo pedido) e quando NÃO usar.
QUANDO = {
    "requisitos-1-preparacao": "Etapa 1 (Preparação) do fluxo de requisitos. Use quando o anexo for uma 'Transcrição base' "
        "(parte-NN.md, com blocos [T-XXX]) e o pedido for preparar/limpar a parte. NÃO use para extrair regras.",
    "requisitos-2-extracao": "Etapa 2 (Extração) do fluxo de requisitos. Use quando o anexo for a transcricao-preparada.md "
        "inteira e o pedido for extrair a reunião. NÃO use com parte-NN.md nem para preparar.",
    "requisitos-2-extracao-partes": "Etapa 2 (Extração por parte, só para reunião longa). Use só quando o anexo for "
        "transcricao-preparada-parte-NN.md e o pedido for extrair a parte. NÃO use com a transcrição inteira.",
    "requisitos-2-5-reconciliacao": "Etapa 2.5 (Reconciliação) do fluxo de requisitos. Use só quando os anexos forem as "
        "extracao-parte-NN.md e o pedido for reconciliar/juntar as partes.",
    "requisitos-3-consolidacao": "Etapa 3 (Consolidação) do fluxo de requisitos. Use só quando os anexos forem a "
        "extracao-reconciliada.md e o recorte-chave.md e o pedido for consolidar em requisitos e critérios de aceite (JSON).",
    "requisitos-4-documento": "Etapa 4 (Documento padrão) do fluxo de requisitos. Use só quando o anexo for o "
        "consolidacao.json e o pedido for gerar o documento de levantamento de requisitos.",
}


MODO_GEM = """
# Como você trabalha nesta habilidade ({nome})
- Você roda como habilidade do Gemini e **não executa código**. Os scripts do fluxo (`preparar_blocos.py`, `resolver_evidencias.py`, `validar_rastreabilidade.py`) são rodados pelo usuário no computador dele, entre as etapas, com o `passo.py`. Quando o texto abaixo citar um script, entenda que **o usuário** o roda.
- **Anexos desta etapa:** {entradas}. Use só o que foi anexado ou colado. Se faltar um arquivo obrigatório, diga qual e pare antes de começar.
- {evidencias}
- **Ciclo de correção:** se o usuário colar um relatório `Evidências não resolvidas` (do resolvedor) ou `Validação de rastreabilidade` (do validador), corrija **somente** os itens apontados, copiando os trechos literalmente da transcrição anexada, e devolva o **arquivo completo** de novo, no mesmo formato. Não resuma nem omita o que já estava certo.
- **Formato da resposta:** {formato} Nenhum texto antes dos blocos; depois deles, no máximo uma linha curta. Nunca abrevie linhas de tabela com `...` nem escreva "(demais itens iguais)".
- **Resposta longa demais:** se não couber numa resposta, pare ao fim de uma linha completa, feche o bloco de código e escreva `CONTINUA` fora dele. Quando o usuário disser "continue", abra um novo bloco (com a mesma linha `ARQUIVO:`) e siga exatamente da linha seguinte, sem repetir cabeçalho.
"""

EVID_SKILL1 = ("**IDs:** copie `[T-XXX]`, horário e falante exatamente como vieram na parte anexada. "
               "O validador do usuário compara cada bloco com a base.")
EVID_RESOLVEDOR = ("**Evidências novas:** escreva sempre como trecho literal (`{{trecho}}` no Markdown, "
                   "`{\"trecho\": \"...\"}` no JSON), nunca digite um `[T-XXX]` novo à mão: o resolvedor do usuário "
                   "põe o ID e o horário. Evidências que já vieram com `[T-XXX] [HH:MM:SS]` da etapa anterior "
                   "são copiadas como estão.")


def formato(arquivos):
    nomes = " e ".join(f"`{a}`" for a in arquivos)
    um = len(arquivos) == 1
    return (f"entregue {'o arquivo' if um else 'cada arquivo'} {nomes} em {'um bloco' if um else 'um bloco próprio'} "
            f"de código, com a linha `ARQUIVO: <nome>` logo antes do bloco (troque `NN` pelo número da parte).")


def trocar(texto, velho, novo, skill, regex=False):
    n = len(re.findall(velho, texto, re.M)) if regex else texto.count(velho)
    if n == 0:
        sys.exit(f"ERRO em {skill}: não achei o trecho a adaptar: {velho[:80]!r}. A skill mudou? Ajuste gerar_gems.py.")
    return re.sub(velho, novo, texto, flags=re.M) if regex else texto.replace(velho, novo)


def adaptar(texto, skill):
    linhas = texto.split("\n")
    out = []
    pular = False
    for i, l in enumerate(linhas):
        if pular:
            pular = False
            continue
        # "Se o ambiente executar código, rode ..." (com ou sem o comando na linha seguinte)
        if re.match(r"^- Se o ambiente executar código", l):
            if i + 1 < len(linhas) and re.match(r"^\s+`python", linhas[i + 1]):
                pular = True
            continue
        if l.startswith("- **Sem ambiente de código:**"):
            continue
        if re.match(r"^\s+`python scripts/", l):  # linha só com o comando
            if out and out[-1].endswith(":"):
                sufixo = "." if "rode o resolvedor" in out[-1] else " (o usuário roda o resolvedor no computador dele)."
                out[-1] = out[-1][:-1] + sufixo
            continue
        if l.startswith("  (o `--parte` limita"):
            continue
        out.append(l)
    t = "\n".join(out)
    t = t.replace("- Depois rode o resolvedor, que troca", "- Depois o usuário roda o resolvedor, que troca")
    t = re.sub(r"\s*e rode `python scripts/[^`]*`", " (o usuário roda o resolvedor no computador dele)", t)
    t = re.sub(r"Corrija o trecho e rode de novo\.|corrija e rode de novo\.",
               "O usuário cola o relatório na conversa: corrija só esses trechos e devolva o arquivo completo.", t)
    return t


def especificos(t, skill):
    if skill == "skill-preparacao.txt":
        t = trocar(t, r"^- \*\*Se receber a transcrição bruta\*\*.*$",
                   "- **Se receber a transcrição bruta** (sem IDs `[T-XXX]`): não processe. Peça ao usuário para rodar "
                   "`python gemini/passo.py 0 <arquivo>` e anexar o `parte-NN.md` gerado. **Nunca numere blocos manualmente.**",
                   skill, regex=True)
        t = trocar(t, r"^- Ao final, entregue \*\*um único\*\*.*$",
                   "- Nesta habilidade, processe **uma parte por mensagem** e entregue os dois arquivos **daquela parte**: "
                   "`transcricao-preparada-parte-NN.md` (com o cabeçalho copiado da parte) e `relatorio-preparacao-parte-NN.md`. "
                   "O `passo.py` do usuário junta as partes num único `transcricao-preparada.md` e num único `relatorio-preparacao.md`.",
                   skill, regex=True)
        t = trocar(t, "Entregue dois blocos em Markdown:",
                   "Entregue dois blocos em Markdown (nesta habilidade: `transcricao-preparada-parte-NN.md` e "
                   "`relatorio-preparacao-parte-NN.md`, cada um precedido da linha `ARQUIVO: <nome>`):", skill)
    if skill == "skill-extracao.txt":
        t = trocar(t, "- **Entrada principal:** `transcricao-preparada.md` (já revisada no checkpoint do analista)",
                   "- **Entrada principal:** `transcricao-preparada.md` (já revisada no checkpoint do analista; nesta "
                   "habilidade você recebe só o trecho da parte, `transcricao-preparada-parte-NN.md`)", skill)
    return t


# ------------------------------------------------------------------ Skill 2 da reunião inteira (extração + reconciliação)
# Montada a partir das habilidades geradas de extração por parte e de reconciliação, seção por seção.

TITULO = re.compile(r"^# (Como você trabalha.*|Papel|Entradas|Listas fechadas.*|Como escrever as evidências.*|"
                    r"Passo \d+:.*|Conferência antes de entregar|Saída obrigatória|Pessoas: .*|"
                    r"Transcrições longas|Formato do JSON)$")


def secoes(texto):
    """Divide em seções de nível 1 (só os títulos conhecidos; '# ' dentro de modelos não conta)."""
    out, atual = {}, None
    for linha in texto.split("\n"):
        m = TITULO.match(linha)
        if m:
            atual = m.group(1)
            out[atual] = []
        if atual:
            out[atual].append(linha)
    return {k: "\n".join(v).strip() + "\n" for k, v in out.items()}


def sec(s, prefixo):
    achados = [k for k in s if k.startswith(prefixo)]
    if len(achados) != 1:
        sys.exit(f"ERRO: seção '{prefixo}' achada {len(achados)} vez(es) em {list(s)}. A skill original mudou?")
    return s[achados[0]]


def extracao_unica(txt_extracao, txt_reconciliacao):
    e, r = secoes(txt_extracao), secoes(txt_reconciliacao)
    fluxo = re.search(r"^`Etapa 0 \(script\) -> .*`", sec(e, "Papel"), re.M).group(0)
    papel = (
        "# Papel\n"
        "Você é a Skill 2 (Extração) do fluxo de Requisitos e QA:\n"
        f"{fluxo}.\n"
        "Seu objetivo é **extrair, classificar e estruturar** o conteúdo relevante da **reunião inteira, de uma vez**: regras, "
        "mudanças de ideia ao longo de toda a reunião (inclusive correções feitas muito depois do que corrigem), dúvidas, "
        "cenários de QA e a cobertura do roteiro. Esta é a **única etapa que lê a reunião inteira**: depois dela, um script "
        "separa só as falas que você citou (e os pontos-chave que ficaram sem citação) para as Skills 3 e 4.\n"
        "Esta etapa **NÃO inventa regras, NÃO preenche lacunas por suposição, NÃO escolhe entre valores divergentes, NÃO cria "
        "frases ou citações que não estejam na transcrição preparada** e **NÃO altera o sentido literal das falas**.\n")
    ent = sec(e, "Entradas")
    ent = trocar(ent, r"^- \*\*Entrada principal:\*\*.*$",
                 "- **Entrada principal:** `transcricao-preparada.md` inteira (já revisada no checkpoint do analista).",
                 "extração única", regex=True)
    ent = trocar(ent, "`relatorio-preparacao.md` (somente as linhas dos IDs desta parte)", "`relatorio-preparacao.md`",
                 "extração única")
    p1 = trocar(sec(e, "Passo 1"), r"^- Dê a cada achado um ID no formato `E<parte>.*$",
                "- Dê a cada regra um ID `R-01`, `R-02`, ... e um **Tópico-chave** curto e estável (ex.: \"Aprovação de "
                "pedido — limite de valor\"). A mesma regra citada em momentos diferentes da reunião vira **uma linha**, com "
                "**todas** as evidências; regras diferentes sobre o mesmo tópico ficam em linhas separadas.",
                "extração única", regex=True)
    p2 = (
        "# Passo 2: Rastrear mudanças de ideia e complementos ao longo da reunião\n"
        "- Registre toda fala que altera, refina, adiciona exceção, ajusta prazo/valor ou complementa algo dito antes, **em "
        "qualquer ponto da reunião** (inclusive 20 ou 30 minutos depois, e retomadas como \"voltando naquele ponto\", \"como eu "
        "falei antes\", \"na verdade aquele prazo...\"), com a linha do tempo completa (evidência original -> alteração -> "
        "desdobramento), atualizando a regra **sem apagar a versão anterior**.\n"
        "- **Só ligue** uma retomada a uma regra quando ela se referir de forma identificável ao mesmo assunto (mesmo parâmetro, "
        "entidade, fluxo ou valor). Quando a ligação **não** for clara, não ligue: registre uma linha `Dúvida` em pendências "
        "(\"Possível relação com [Tópico-chave] — confirmar com o cliente\"), com as evidências das duas pontas.\n")
    p3 = trocar(sec(r, "Passo 3"), "Pendência esclarecida em outra parte", "Pendência esclarecida em outro momento da reunião",
                "extração única")
    p4 = trocar(sec(e, "Passo 3"), "# Passo 3: Separar", "# Passo 4: Separar", "extração única")
    p4 = trocar(p4, "o que foi esclarecido ou decidido na própria parte", "o que foi esclarecido ou decidido na reunião",
                "extração única")
    p5 = trocar(sec(e, "Passo 4"), "# Passo 4: Extrair", "# Passo 5: Extrair", "extração única")
    p6 = trocar(sec(r, "Passo 4"), "# Passo 4: Medir", "# Passo 6: Medir", "extração única")
    conf = (
        "# Conferência antes de entregar\n"
        "Antes de responder, confira e corrija o que falhar:\n"
        "- Toda evidência nova é um trecho literal `{{...}}` copiado da `transcricao-preparada.md`.\n"
        "- Todo texto entre aspas existe palavra por palavra na fala citada na mesma linha.\n"
        "- Nenhuma regra nova foi criada e nenhuma divergência foi resolvida por escolha.\n"
        "- Nenhuma regra foi tratada como `Definida` se havia condição em aberto, dúvida, `[inaudível]` ou `[VERIFICAR: ...]`.\n"
        "- Toda correção ou complemento tardio está ligado à regra original, com as evidências das duas pontas; ligações "
        "incertas estão como `Dúvida`.\n"
        "- Todo item tem Pergunta do roteiro, Tópico-chave e valores das listas fechadas.\n"
        "- Com roteiro, todas as perguntas `P1` a `P10` estão na Seção 6.\n"
        "- Marcadores de anonimização (ex.: `<EMPRESA_CLIENTE>`) e marcas `[VERIFICAR: ...]` / `[CONFIRMADO: ...]` estão intactos.\n")
    saida = sec(r, "Saída")
    saida = trocar(saida, r"^Base utilizada: \[extracao-parte-01\.md.*$",
                   "Base utilizada: [transcricao-preparada.md + relatorio-preparacao.md + participantes.md + roteiro/glossário, "
                   "conforme enviado]", "extração única", regex=True)
    saida = trocar(saida, "| ID | Origem (Skill 2) | Tópico-chave |", "| ID | Tópico-chave |", "extração única")
    saida = trocar(saida, "|---|---|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|---|", "extração única")
    corpo = [papel, ent, sec(r, "Listas fechadas"), sec(r, "Como escrever as evidências"), p1, p2, p3, p4, p5, p6, conf, saida]
    return "\n".join(c.rstrip() + "\n" for c in corpo)


def yaml_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    pasta = SAIDA / "habilidades"
    gerados = {}
    for arq, nome_skill, rotulo, entradas, saidas in GEMS:
        txt = (RAIZ / arq).read_text(encoding="utf-8")
        descricao, resto = txt.split("\n", 1)
        resto = adaptar(especificos(resto, arq), arq)
        if "python scripts/" in resto or "ambiente executar código" in resto:
            sys.exit(f"ERRO em {arq}: sobrou instrução de rodar código: {re.findall(r'.*(?:python scripts/|ambiente executar).*', resto)[:2]}")
        etapa = rotulo.split(" · ")[0].replace("Requisitos ", "")
        desc = f"{QUANDO[nome_skill]} {descricao.strip()}"
        bloco = MODO_GEM.format(nome=rotulo, entradas=entradas, formato=formato(saidas),
                                evidencias=EVID_SKILL1 if arq == "skill-preparacao.txt" else EVID_RESOLVEDOR)
        final = f"---\nname: {nome_skill}\ndescription: {yaml_str(desc)}\n---\n{bloco}{resto}"
        (pasta / nome_skill).mkdir(parents=True, exist_ok=True)
        (pasta / nome_skill / "SKILL.md").write_text(final, encoding="utf-8")
        gerados[nome_skill] = final
        print(f"OK  habilidades/{nome_skill}/SKILL.md ({len(final):>6} caracteres; descrição {len(desc)})  <- {arq}")

    # Skill 2 padrão: reunião inteira numa conversa (a extração por parte + 2.5 fica para reunião longa)
    nome_skill, rotulo = "requisitos-2-extracao", "Requisitos 2 · Extração da reunião inteira"
    corpo = extracao_unica(gerados["requisitos-2-extracao-partes"], gerados["requisitos-2-5-reconciliacao"])
    bloco = MODO_GEM.format(nome=rotulo, evidencias=EVID_RESOLVEDOR,
                            entradas="`transcricao-preparada.md` (inteira), `relatorio-preparacao.md`, `participantes.md` "
                                     "e o roteiro, se houver",
                            formato=formato(["extracao-reconciliada.md"]).replace(" (troque `NN` pelo número da parte)", ""))
    desc = (f"{QUANDO[nome_skill]} Extrai da reunião inteira, de uma vez, regras, mudanças de ideia ao longo da reunião, "
            "dúvidas, cenários de QA e a cobertura do roteiro, com evidências por trecho literal, preservando negações, "
            "valores e marcadores de anonimização.")
    final = f"---\nname: {nome_skill}\ndescription: {yaml_str(desc)}\n---\n{bloco}\n{corpo}"
    if re.search(r"E<parte>|desta parte|esta parte|extracao-parte", corpo):
        sys.exit(f"ERRO em {nome_skill}: sobrou referência a partes: "
                 f"{re.findall(r'.*(?:E<parte>|desta parte|esta parte|extracao-parte).*', corpo)[:3]}")
    (pasta / nome_skill).mkdir(parents=True, exist_ok=True)
    (pasta / nome_skill / "SKILL.md").write_text(final, encoding="utf-8")
    print(f"OK  habilidades/{nome_skill}/SKILL.md ({len(final):>6} caracteres; descrição {len(desc)})  <- extração + reconciliação")


if __name__ == "__main__":
    main()
