#!/usr/bin/env python3
"""
passo.py — faz a ponte entre as habilidades do Gemini e os scripts locais (fluxo de etapas separadas).

Cada etapa é uma habilidade própria, numa conversa NOVA do Gemini:
  etapa 1  requisitos-1-extracao      lê a reunião inteira: contexto, objetivo, requisitos e pendências
  etapa 2  requisitos-2-consolidacao  lê o extracao.json e o recorte-chave (não a reunião inteira):
                                      critérios de aceite, escopo, cobertura e falas importantes que ficaram de fora
  etapa 3  requisitos-3-revisao       obrigatória: revisão independente; lê a reunião e o requisitos.json e só aponta
Depois de cada etapa, este script:
  1. guarda a resposta bruta em respostas/;
  2. separa os blocos de código JSON (aceita a resposta dividida em vários blocos ou com CONTINUA) e junta;
  3. roda o resolvedor (troca {"trecho": ...} por ID e horário da fala) e o validador no conjunto até aqui;
  4. se der erro: grava correcao.txt (e copia) com a mensagem para colar NA MESMA conversa;
  5. se passar: prepara a pasta enviar/ da etapa seguinte (depois da etapa 2, junta o requisitos.json para a
     revisão); depois da etapa 3 monta o documento (Markdown e Word) com o Anexo E (apontamentos da revisão).

Comandos (a resposta pode ser arquivo ou "-" para ler da entrada padrão):
  python gemini/passo.py 0 TRANSCRICAO [--nome "Nome da reunião"]   script: numera as falas e tira só ruído certo
  python gemini/passo.py anonimizar                                  depois de preencher participantes.md e sigilosos.txt
  python gemini/passo.py 1 RESPOSTA...                              etapa 1 (extração)
  python gemini/passo.py 2 RESPOSTA...                              etapa 2 (consolidação); já prepara a revisão
  python gemini/passo.py revisao                                     prepara de novo os anexos da etapa 3
  python gemini/passo.py 3 RESPOSTA...                              etapa 3 (revisão) e documento com o Anexo E
  python gemini/passo.py documento                                   remonta o documento a partir das etapas aprovadas
  python gemini/passo.py status                                      o que já foi feito e o que falta

Privacidade: nada vai para o Gemini antes do "anonimizar" (nomes viram papéis, termos sigilosos viram <MARCADOR>).
Os originais ficam em privado/ (nunca anexe). No fim sai também o documento com os termos reais (-nomes-reais).
Opção --pasta (padrão: ./execucao-gemini). Coloque o roteiro como roteiro.md (ou .txt/.docx/.pdf) dentro da pasta.
Sem dependências externas.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import sistema  # noqa: E402  (área de transferência e terminal, Windows ou Linux)

PREPARAR = RAIZ / "preparar_transcricao.py"
RESOLVER = RAIZ / "resolver_evidencias.py"
VALIDAR = RAIZ / "validar_rastreabilidade.py"
ANONIMIZAR = RAIZ / "anonimizar.py"
PONTOS = RAIZ / "buscar_pontos_chave.py"
DOCUMENTO = RAIZ / "gerar_documento.py"
EXPORTAR = RAIZ / "exportar_docx.py"
LIMITE_TESTADO_SEG = 2 * 3600  # acima disso o fluxo funciona, mas não foi medido contra gabarito

# etapa: (nome, habilidade, listas obrigatórias, arquivo aprovado, o que a IA lê para achar os trechos)
ETAPAS = {
    1: ("extração", "requisitos-1-extracao", ["contexto", "requisitos", "pendencias"], "etapa-1.json",
        "transcricao.md"),
    2: ("consolidação", "requisitos-2-consolidacao", ["criterios_aceite", "escopo", "cobertura_roteiro"],
        "etapa-2.json", "recorte-chave.md"),
    3: ("revisão independente", "requisitos-3-revisao", ["apontamentos"], "etapa-3.json", "transcricao.md"),
}
SAIDAS_FINAIS = ("requisitos.json", "validacao.md", "falas-sem-citacao.md", "levantamento-requisitos.md",
                 "levantamento-requisitos.docx", "levantamento-requisitos-nomes-reais.md",
                 "levantamento-requisitos-nomes-reais.docx")
RE_FENCE = re.compile(r"^(`{3,})([^\n]*)\n(.*?)^\1[ \t]*$", re.M | re.S)
RE_ID_REQ = re.compile(r"^(RF|RNF)-\d{2,}$")

MSG_CORRECAO = (
    "O script local apontou problemas na etapa {n}. Corrija SOMENTE os itens abaixo, copiando os trechos "
    "literalmente do {fonte} anexado, e devolva o ARQUIVO etapa-{n}.md COMPLETO no mesmo formato "
    "(parte legível + dados em bloco json). Não resuma nem omita o que já estava certo.\n\n"
)


class Fluxo:
    def __init__(self, pasta: Path):
        self.p = pasta
        self.saida = pasta / "saida"

    def roteiro(self):
        return sorted(self.p.glob("roteiro.*")) + sorted(self.p.glob("glossario.*"))

    def ok(self, n):
        return (self.p / ETAPAS[n][3]).exists()

    def enviar(self, n, arquivos):
        destino = self.p / "enviar"
        if destino.exists():
            shutil.rmtree(destino)
        destino.mkdir(parents=True)
        for a in arquivos:
            shutil.copy(a, destino / a.name)
        print(f"\n>>> PRÓXIMO: etapa {n} ({ETAPAS[n][0]}), conversa NOVA no Gemini, com @{ETAPAS[n][1]} no pedido, "
              f"anexando os arquivos de:\n    {destino}")
        for a in sorted(destino.iterdir()):
            print(f"      - {a.name}")
        print(f"    Depois: python gemini/passo.py {n} resposta.txt")


def rodar(cmd, cwd):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8"] + [str(c) for c in cmd], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def para_seg(h):
    n = [int(x) for x in h.split(":")] if h else []
    return n[0] * 3600 + n[1] * 60 + n[2] if len(n) == 3 else None


# ------------------------------------------------------------------ respostas da IA


def ler_respostas(caminhos, f: Fluxo, rotulo):
    textos = [sys.stdin.read() if c == "-" else Path(c).read_text(encoding="utf-8-sig") for c in caminhos]
    pasta = f.p / "respostas"
    pasta.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    (pasta / f"{rotulo}-{marca}.txt").write_text("\n\n=====\n\n".join(textos), encoding="utf-8")
    return textos


def blocos_json(textos):
    """Devolve (lista de dicts, erro). Cada bloco de código deve ser um JSON completo; se um bloco foi cortado no
    meio (CONTINUA), tenta juntá-lo com o seguinte."""
    crus = []
    for t in textos:
        fechados = list(RE_FENCE.finditer(t))
        # o bloco ```markdown da parte legível (ou qualquer bloco que não seja json) não entra
        achados = [m.group(3) for m in fechados
                   if m.group(2).strip().lower() not in ("markdown", "md", "text", "")
                   or m.group(3).lstrip().startswith(("{", '"', "["))]
        resto = t[fechados[-1].end():] if fechados else t
        aberto = re.search(r"^`{3,}[^\n]*\n(.*)\Z", resto, re.M | re.S)
        if aberto:  # último bloco sem a cerca de fechamento: resposta cortada (ou continua no próximo pedaço)
            achados.append(aberto.group(1))
        elif not fechados:  # copiou sem as cercas ```
            ini, fim = t.find("{"), t.rfind("}")
            achados = [t[ini:fim + 1]] if ini >= 0 and fim > ini else []
        crus += [a for a in achados if a.strip()]
    if not crus:
        return [], "Não achei nenhum JSON na resposta. Confira se copiou ou baixou a resposta inteira."
    dicts, pendente = [], ""
    for c in crus:
        pendente += c
        try:
            d = json.loads(pendente)
        except json.JSONDecodeError:
            continue
        if not isinstance(d, dict):
            return [], "O JSON da resposta não é um objeto { ... }."
        dicts.append(d)
        pendente = ""
    if pendente:
        try:
            json.loads(pendente)
        except json.JSONDecodeError as e:
            return [], (f"O JSON está incompleto ou inválido ({e.msg}, linha {e.lineno}). Provavelmente a resposta foi "
                        "cortada. Devolva o JSON da etapa dividido em vários blocos de código, cada um completo e válido.")
    return dicts, None


RE_AVISO = re.compile(r"^[\s>*_-]*Aviso:\**\s*(.+?)\s*$", re.M)


def fora_dos_blocos(t):
    return RE_FENCE.sub("", t)


def gemini_parou(f: Fluxo, n, textos):
    """Resposta sem dados: o Gemini parou de propósito (pergunta, arquivo faltando, pedido fora do escopo,
    escalonamento). Não é erro de formato: não gera correção; mostra o que ele disse para o analista decidir."""
    linhas = [l.strip() for t in textos for l in fora_dos_blocos(t).splitlines() if l.strip()]
    (f.p / "correcao.txt").unlink(missing_ok=True)
    print(f"\n>>> O GEMINI NÃO ENTREGOU OS DADOS DA ETAPA {n}. Ele respondeu:")
    for l in linhas[:12]:
        print("    | " + l[:200])
    if len(linhas) > 12:
        print(f"    | ... (mais {len(linhas) - 12} linha(s) em respostas/)")
    print("    Leia e decida: se faltou arquivo, anexe na MESMA conversa; se ele perguntou, responda; se recusou um pedido\n"
          "    fora do escopo, use o pedido padrão da etapa. Depois pegue a resposta nova.")
    sys.exit(3)


def registrar_avisos(f: Fluxo, n, textos):
    """Linhas 'Aviso:' da parte legível: o que o Gemini assumiu. Vão para avisos-etapa-N.txt e aparecem na tela."""
    avisos = [m.group(1) for t in textos for m in RE_AVISO.finditer(fora_dos_blocos(t))]
    arq = f.p / f"avisos-etapa-{n}.txt"
    arq.unlink(missing_ok=True)
    if avisos:
        arq.write_text("\n".join(avisos) + "\n", encoding="utf-8")
        for av in avisos:
            print(f"    Aviso do Gemini (etapa {n}): {av}")


def tabelas_legiveis(textos):
    """Parte legível: {título da seção ##: [linhas da tabela, cada uma uma lista de células]}, fora dos blocos de código."""
    secoes, atual = {}, None
    for t in textos:
        # tira os blocos json; o conteúdo de um bloco ```markdown (se o Gemini embrulhar a parte legível) fica
        fora = RE_FENCE.sub(lambda m: m.group(3) if m.group(2).strip().lower() in ("markdown", "md") else "", t)
        for linha in fora.splitlines():
            l = linha.strip()
            if l.startswith("## "):
                atual = l[3:].strip().lower()
                secoes.setdefault(atual, [])
            elif atual and l.startswith("|") and not re.fullmatch(r"\|[\s:|-]+\|?", l):
                secoes[atual].append([c.strip().strip("*`").strip() for c in l.strip("|").split("|")])
    return {k: v[1:] for k, v in secoes.items() if v}  # a 1ª linha de cada tabela é o cabeçalho


def conferir_legivel(n, d, textos):
    """A parte legível (que a coordenação lê) precisa dizer o mesmo que o JSON (que o script confere)."""
    tab = tabelas_legiveis(textos)
    if not tab:
        return ["Faltou a parte legível (título e tabelas em Markdown) antes dos dados."]
    def secao(prefixo):
        return next((v for k, v in tab.items() if k.startswith(prefixo)), None)
    erros = []
    if n == 1:
        linhas = secao("requisitos")
        if linhas is None:
            return ["Faltou a tabela '## Requisitos' na parte legível."]
        leg = {c[0]: c for c in linhas if c and RE_ID_REQ.match(c[0])}
        js = {r.get("id"): r for r in d.get("requisitos", [])}
        for rid in sorted(set(js) - set(leg)):
            erros.append(f"{rid} está no JSON e falta na tabela de requisitos.")
        for rid in sorted(set(leg) - set(js)):
            erros.append(f"{rid} está na tabela de requisitos e falta no JSON.")
        for rid in sorted(set(js) & set(leg)):
            st = js[rid].get("status")
            if st and st not in leg[rid]:
                erros.append(f"{rid}: no JSON o status é '{st}', na tabela é '{leg[rid][2] if len(leg[rid]) > 2 else '?'}'.")
        pend = secao("pendências") or secao("pendencias")
        if pend is not None and len(pend) != len(d.get("pendencias", [])):
            erros.append(f"A tabela de pendências tem {len(pend)} linha(s) e o JSON tem {len(d.get('pendencias', []))}.")
    else:
        pares = {2: [("critérios", "criterios_aceite"), ("escopo", "escopo")], 3: [("apontamentos", "apontamentos")]}[n]
        for titulo, chave in pares:
            linhas = secao(titulo)
            if linhas is None:
                if d.get(chave):
                    erros.append(f"Faltou a tabela '## {titulo.capitalize()}' na parte legível.")
                continue
            if len(linhas) != len(d.get(chave, [])):
                erros.append(f"A tabela '{titulo}' tem {len(linhas)} linha(s) e o JSON tem {len(d.get(chave, []))}.")
    return erros


def juntar(dicts):
    """Listas se somam (requisitos de um bloco + do outro); o resto vale o primeiro que apareceu."""
    out = {}
    for d in dicts:
        for k, v in d.items():
            if isinstance(v, list):
                out.setdefault(k, [])
                out[k] += v
            elif k not in out or out[k] in (None, "", {}):
                out[k] = v
    return out


def correcao(f: Fluxo, n, relatorio: str):
    texto = MSG_CORRECAO.format(n=n, fonte=ETAPAS[n][4]) + relatorio.strip() + "\n"
    (f.p / "correcao.txt").write_text(texto, encoding="utf-8")
    copiou = " (já copiada para a área de transferência)" if sistema.copiar(texto) else ""
    print(f"\n!!! Deu erro. Cole na MESMA conversa do Gemini a mensagem de {f.p / 'correcao.txt'}{copiou}.")
    print("    Depois rode este mesmo comando de novo com a nova resposta.")


def so_erros(relatorio_validador: str):
    linhas = [l for l in relatorio_validador.splitlines() if l.startswith("| ERRO")]
    return "# Validação de rastreabilidade (só os erros)\n| Nível | Arquivo | Linha | Problema |\n|---|---|---|---|\n" \
        + "\n".join(linhas)


def validar(f: Fluxo, arquivos, rotulo, extra=()):
    cod, out = rodar([VALIDAR, "--base", "saida/falas.json", "--preparada", "saida/transcricao.md",
                      "--relatorio-preparacao", "saida/limpeza.md"] + list(arquivos) + list(extra), f.p)
    resumo = re.search(r"Resultado: .*", out)
    print(f"Validador ({rotulo}): {resumo.group(0).replace('**', '') if resumo else out[-300:]}")
    return cod, out


def mostrar_avisos(relatorio_validador: str):
    """Avisos que o analista precisa ver (não bloqueiam): requisito em aberto sem pendência ligada."""
    avisos = [l.split("|")[4].strip() for l in relatorio_validador.splitlines()
              if l.startswith("| AVISO") and "nenhuma pendência aponta" in l]
    if avisos:
        print(f"    Aviso: {len(avisos)} requisito(s) em aberto sem pendência ligada (entram no Anexo A):")
        for av in avisos[:6]:
            print(f"      - {av.split(' e nenhuma')[0]}")


def conjunto(f: Fluxo, ate, rascunho=None):
    """Junta as etapas aprovadas até 'ate'. Os apontamentos da revisão entram como apontamentos_revisao.
    rascunho: a etapa 'ate' ainda em conferência (arquivo em rascunhos/), que substitui a aprovada."""
    def arq(n):
        return rascunho if (rascunho and n == ate) else f.p / ETAPAS[n][3]
    d = juntar([json.loads(arq(n).read_text(encoding="utf-8")) for n in (1, 2) if n <= ate and arq(n).exists()])
    if ate >= 3 and arq(3).exists():
        rev = json.loads(arq(3).read_text(encoding="utf-8"))
        d["apontamentos_revisao"] = rev.get("apontamentos", [])
    d.pop("etapa", None)
    d.pop("apontamentos", None)
    d["reuniao"] = json.loads((f.saida / "falas.json").read_text(encoding="utf-8"))["reuniao"]
    return d


# ------------------------------------------------------------------ etapas


def etapa0(f: Fluxo, a):
    cmd = [PREPARAR, Path(a.args[0]).resolve(), "--saida", f.saida]
    if a.nome:
        cmd += ["--nome-reuniao", a.nome]
    f.p.mkdir(parents=True, exist_ok=True)
    cod, out = rodar(cmd, f.p)
    print(out)
    if cod != 0:
        sys.exit(1)
    shutil.copy(f.saida / "participantes.md", f.p / "participantes.md")
    falas = json.loads((f.saida / "falas.json").read_text(encoding="utf-8"))["falas"]
    seg = [s for s in (para_seg(b["inicio"]) for b in falas) if s is not None]
    if seg and seg[-1] > LIMITE_TESTADO_SEG:
        print(f"AVISO: reunião com mais de 2h ({falas[-1]['inicio']}). O fluxo roda igual (a IA lê tudo de uma vez), "
              "mas só foi medido contra gabarito em reuniões de até 1h30: revise com mais cuidado.")
    cod, out = rodar([ANONIMIZAR, f.p, "--sugerir"], f.p)
    print(out)
    print(f"\n>>> PRIVACIDADE (antes de qualquer envio ao Gemini), na pasta {f.p}:")
    print("    1. participantes.md: troque cada 'A confirmar' pelo papel/área da pessoa (ex.: Diretor Comercial (Empresa X))")
    print("    2. sigilosos.txt: tire o '# ' dos termos sigilosos (empresas, clientes, pessoas de fora) ou acrescente outros")
    print("    Depois: python gemini/passo.py anonimizar")


def anonimizar(f: Fluxo, a):
    cod, out = rodar([ANONIMIZAR, f.p], f.p)
    print(out)
    if cod != 0:
        sys.exit(1)
    shutil.copy(f.saida / "transcricao.md", f.p / "transcricao.md")
    f.enviar(1, [f.p / "transcricao.md", f.p / "participantes.md"] + f.roteiro())


def preparar_etapa2(f: Fluxo):
    """Recorte-chave + extração aprovada: é o que a consolidação recebe (não a reunião inteira)."""
    cod, out = rodar([PONTOS, "--transcricao", "saida/transcricao.md", "--json", ETAPAS[1][3],
                      "--recorte", "recorte-chave.md"], f.p)
    print(f"Recorte: {out}")
    shutil.copy(f.p / ETAPAS[1][3], f.p / "extracao.json")
    f.enviar(2, [f.p / "extracao.json", f.p / "recorte-chave.md", f.p / "participantes.md"] + f.roteiro())


def juntar_requisitos(f: Fluxo):
    """requisitos.json = etapas aprovadas juntas (com a revisão, se já houver), conferido pelo validador."""
    (f.p / "requisitos.json").write_text(json.dumps(conjunto(f, 3), ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8")
    cod, out = validar(f, ["requisitos.json"], "conjunto final", ["--saida-relatorio", "validacao.md"])
    if cod != 0:
        print(so_erros(out))
        sys.exit("O conjunto final tem erro (veja acima). Corrija a etapa indicada e rode a etapa de novo.")


def preparar_revisao(f: Fluxo, a=None):
    if not (f.ok(1) and f.ok(2)):
        sys.exit("A revisão é feita sobre as etapas 1 e 2 aprovadas: termine-as antes.")
    juntar_requisitos(f)
    f.enviar(3, [f.p / "transcricao.md", f.p / "requisitos.json", f.p / "participantes.md"])
    print("    A revisão é obrigatória: o documento só é montado depois dela.")


def etapa(f: Fluxo, n, a):
    nome, _, chaves, arquivo, _ = ETAPAS[n]
    for anterior in range(1, min(n, 3)):
        if not f.ok(anterior):
            sys.exit(f"A etapa {anterior} ainda não passou na conferência. Termine-a antes da etapa {n}.")
    textos = ler_respostas(a.args, f, f"etapa-{n}")
    dicts, erro = blocos_json(textos)
    if not dicts and erro and erro.startswith("Não achei nenhum JSON") and any(t.strip() for t in textos):
        gemini_parou(f, n, textos)
    if erro:
        correcao(f, n, erro)
        return
    d = juntar(dicts)
    faltam = [k for k in chaves if not isinstance(d.get(k), list)]
    if n == 1:
        if not isinstance(d.get("objetivo"), dict):
            faltam.append("objetivo (objeto com levantamento e entrega)")
        if not isinstance(d.get("demanda_de_dados"), bool):
            faltam.append("demanda_de_dados (true ou false)")
    if faltam:
        outra = d.get("etapa")
        dica = f" A resposta parece ser da etapa {outra}." if outra and outra != n else ""
        correcao(f, n, f"Faltou no JSON da etapa {n}: {', '.join(faltam)}.{dica}")
        return
    erros_leg = conferir_legivel(n, d, textos)
    if erros_leg:
        correcao(f, n, "# Parte legível diferente do JSON\nA parte legível tem de dizer exatamente o mesmo que os dados. "
                       "Corrija a que estiver errada:\n" + "\n".join(f"- {e}" for e in erros_leg))
        return
    if n == 1:
        alheias = [k for k in ("criterios_aceite", "escopo", "cobertura_roteiro", "apontamentos")
                   if isinstance(d.get(k), list) and d.get(k)]
        if alheias:
            correcao(f, n, f"A etapa 1 só extrai: tire do JSON {', '.join(alheias)} (critérios, escopo e cobertura são "
                           "da etapa 2; apontamentos, da etapa 3) e devolva o arquivo completo.")
            return
    if n == 2 and isinstance(d.get("apontamentos"), list) and d.get("apontamentos"):
        correcao(f, n, "A etapa 2 não revisa: tire os apontamentos do JSON (a revisão é a etapa 3) e devolva o arquivo completo.")
        return
    if n == 2 and isinstance(d.get("requisitos"), list):
        correcao(f, n, "A etapa 2 não altera a extração: devolva só criterios_aceite, escopo, cobertura_roteiro e "
                       "pendencias (as novas), sem a lista de requisitos.")
        return
    if n == 3 and any(isinstance(d.get(k), list) for k in ("requisitos", "criterios_aceite", "escopo")):
        correcao(f, n, "A revisão não corrige o levantamento: devolva só os apontamentos (a correção sugerida vai "
                       "no campo sugestao de cada um), sem requisitos, critérios ou escopo.")
        return
    if n == 3 and len(d.get("apontamentos", [])) > 10:
        correcao(f, n, f"A revisão tem {len(d['apontamentos'])} apontamentos; o limite é 10. Deixe os 10 mais "
                       "importantes e escreva a linha Aviso: dizendo que há mais problemas.")
        return
    (f.p / "rascunhos").mkdir(exist_ok=True)
    rasc = f.p / "rascunhos" / arquivo
    rasc.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    resolvido = f.p / "rascunhos" / ("resolvido-" + arquivo)
    resolvido.unlink(missing_ok=True)
    cod, out = rodar([RESOLVER, rasc, "--base", "saida/transcricao.md", "--saida", resolvido.relative_to(f.p),
                      "--saida-relatorio", "correcao-resolvedor.md"], f.p)
    print(f"Resolvedor: {out.splitlines()[0] if out else ''}")
    if cod != 0:
        correcao(f, n, out)
        return
    # confere o conjunto até aqui (critério aponta para requisito da extração, apontamento para item existente...)
    parcial = f.p / "rascunhos" / "conjunto.json"
    parcial.write_text(json.dumps(conjunto(f, n, resolvido), ensure_ascii=False, indent=2), encoding="utf-8")
    cod, out = validar(f, [parcial.relative_to(f.p)], f"etapas 1 a {n}" if n > 1 else "etapa 1")
    if cod != 0:
        correcao(f, n, so_erros(out))
        com_erro = f.p / "rascunhos" / "com-erro"
        com_erro.mkdir(exist_ok=True)
        shutil.move(str(resolvido), str(com_erro / arquivo))  # reprovado não substitui o que já estava aprovado
        return
    shutil.move(str(resolvido), str(f.p / arquivo))
    print(f"Etapa {n} ({nome}) OK.")
    registrar_avisos(f, n, textos)
    if n == 1:
        mostrar_avisos(out)
    for depois in range(n + 1, 4):  # refez uma etapa: as seguintes foram feitas sobre a versão antiga
        velho = f.p / ETAPAS[depois][3]
        if velho.exists():
            substituidos = f.p / "rascunhos" / "substituidos"
            substituidos.mkdir(exist_ok=True)
            shutil.move(str(velho), str(substituidos / velho.name))
            (f.p / f"avisos-etapa-{depois}.txt").unlink(missing_ok=True)
            print(f"    (a etapa {depois} anterior foi para rascunhos/substituidos: faça-a de novo)")
    if n < 3:
        for velho in SAIDAS_FINAIS:
            if (f.p / velho).exists():  # o documento só volta a existir depois da revisão
                (f.p / velho).unlink()
    if n == 1:
        preparar_etapa2(f)
        return
    if n == 2:
        preparar_revisao(f)
        return
    documento(f, a)


def documento(f: Fluxo, a):
    if not (f.ok(1) and f.ok(2) and f.ok(3)):
        sys.exit("O documento só é montado depois das etapas 1, 2 e 3 (revisão) aprovadas: "
                 "rode python gemini/passo.py status.")
    juntar_requisitos(f)
    cod, out = rodar([PONTOS, "--transcricao", "saida/transcricao.md", "--json", "requisitos.json",
                      "--saida", "falas-sem-citacao.md"], f.p)
    print(f"Revisão: {out}")
    cod, out = rodar([DOCUMENTO, "requisitos.json", "--saida", "levantamento-requisitos.md",
                      "--validacao", "validacao.md", "--revisao", "falas-sem-citacao.md",
                      "--transcricao", "saida/transcricao.md"], f.p)
    print(out)
    if cod != 0:
        sys.exit(1)
    cod, out = validar(f, ["levantamento-requisitos.md"], "documento")
    if cod != 0:
        print("    ATENÇÃO: o documento tem referência que não bate com a transcrição; veja:\n" + so_erros(out))
    print(f"\n>>> PRONTO: {f.p / 'levantamento-requisitos.md'}")
    cod, out = rodar([EXPORTAR, "levantamento-requisitos.md"], f.p)
    print("    " + (out if cod == 0 else "Word (.docx) não gerado: " + out))
    if (f.p / "privado" / "mapa.json").exists():  # versão com os termos sigilosos de volta (fica só no computador)
        cod, out = rodar([ANONIMIZAR, f.p, "--restaurar", "levantamento-requisitos.md"], f.p)
        if cod == 0:
            cod2, _ = rodar([EXPORTAR, "levantamento-requisitos-nomes-reais.md"], f.p)
            print("    Com os termos reais (não compartilhe fora da empresa): levantamento-requisitos-nomes-reais.md"
                  + (" e .docx" if cod2 == 0 else ""))
    print("    Revise começando pelo Anexo E (revisão), o Anexo A e o falas-sem-citacao.md.")
    avisos = sorted(f.p.glob("avisos-etapa-*.txt"))
    if avisos:
        print("    O Gemini deixou avisos (o que ele assumiu): " + ", ".join(x.name for x in avisos))


def status(f: Fluxo, a):
    itens = [("Preparação (script)", f.saida / "falas.json"), ("Privacidade", f.p / "privado" / "mapa.json")]
    itens += [(f"Etapa {n}: {ETAPAS[n][0]}" + "", f.p / ETAPAS[n][3]) for n in ETAPAS]
    itens += [("Documento", f.p / "levantamento-requisitos.md")]
    for rot, c in itens:
        print(f"[{'x' if c.exists() else ' '}] {rot}")


def main():
    sistema.preparar_terminal()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("etapa", choices=["0", "anonimizar", "1", "2", "3", "revisao", "documento", "status"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--pasta", default="execucao-gemini", help="pasta de trabalho (padrão: ./execucao-gemini)")
    ap.add_argument("--nome", help="nome da reunião (etapa 0)")
    a = ap.parse_args()
    f = Fluxo(Path(a.pasta).resolve())
    if a.etapa in ("0", "1", "2", "3") and not a.args:
        ap.error(f"a etapa {a.etapa} precisa de um arquivo (ou '-'); veja o uso no topo do arquivo")
    if a.etapa in ("1", "2", "3"):
        return etapa(f, int(a.etapa), a)
    {"0": etapa0, "anonimizar": anonimizar, "revisao": preparar_revisao, "documento": documento,
     "status": status}[a.etapa](f, a)


if __name__ == "__main__":
    main()
