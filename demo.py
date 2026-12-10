#!/usr/bin/env python3
"""
demo.py — o fluxo inteiro rodando na mão com o Gemini web, sem precisar mexer no terminal a cada etapa.

    python demo.py nova REUNIAO.txt [--nome "Nome"]   começa uma análise e fica acompanhando (modo ao vivo)
    python demo.py                                    volta a acompanhar a análise atual (depois de um Ctrl+C)
    python demo.py onde                               só mostra onde parou e copia de novo o pedido
    python demo.py ARQUIVO...                         processa arquivos de resposta e sai (sem acompanhar)

Modo ao vivo: o demo.py fica de olho na pasta de downloads. Em cada etapa ele copia o pedido
(ex.: "@requisitos-1-preparacao Prepare a parte 01") e abre a pasta dos anexos. No Gemini você abre uma conversa
nova, cola o pedido, arrasta os arquivos e BAIXA o arquivo que o Gemini gerar. O demo.py percebe o download,
confere (resolvedor + validador, pelo gemini/passo.py) e já prepara a etapa seguinte.

  - Reprovou: a correção fica copiada; cole na MESMA conversa e baixe o arquivo novo.
  - Resposta em dois arquivos (etapa 1): baixe os dois; ele junta.
  - O Gemini respondeu só em texto, sem arquivo: clique em copiar e aperte Enter no terminal.
  - Privacidade (logo no começo): ele abre participantes.md e sigilosos.txt; preencha, salve e aperte Enter.
    Só depois disso algo vai para o Gemini, já sem nomes de pessoas e empresas.
  - Checkpoint: ele abre a transcrição preparada para revisar as marcas [VERIFICAR]; salve e aperte Enter.

A análise atual fica em execucoes/.atual.
"""

import hashlib
import os
import re
import select
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PASSO = RAIZ / "gemini" / "passo.py"
EXECUCOES = RAIZ / "execucoes"
ATUAL = EXECUCOES / ".atual"

PEDIDOS = {  # o mesmo texto do painel
    "1": ("requisitos-1-preparacao", "Prepare a parte {nn}", "etapa-1-parte-{nn}"),
    "2": ("requisitos-2-extracao", "Extraia a reunião", "etapa-2"),
    "2-parte": ("requisitos-2-extracao-partes", "Extraia a parte {nn}", "etapa-2-parte-{nn}"),
    "2.5": ("requisitos-2-5-reconciliacao", "Reconcilie as partes", "etapa-2.5"),
    "3": ("requisitos-3-consolidacao", "Consolide em JSON", "etapa-3"),
    "4": ("requisitos-4-documento", "Gere o documento de requisitos", "etapa-4"),
}
NOMES = {"privacidade": "Privacidade", "1": "Preparação", "checkpoint": "Checkpoint", "2": "Extração",
         "2.5": "Reconciliação", "3": "Consolidação", "4": "Documento"}
EXTENSOES = {".md", ".json", ".txt"}

AO_VIVO = False  # muda as instruções: no modo ao vivo não se digita comando


class Parar(Exception):
    """Mensagem para quem está usando. Fora do modo ao vivo encerra; no modo ao vivo só avisa e continua."""


# ------------------------------------------------------------------ cores (só se for terminal)

def _cor(codigo):
    return (lambda t: f"\033[{codigo}m{t}\033[0m") if sys.stdout.isatty() else (lambda t: t)


VERDE, VERMELHO, AMARELO, AZUL, NEGRITO, CINZA = (_cor(c) for c in ("32", "31", "33", "36", "1", "2"))


# ------------------------------------------------------------------ área de transferência e janelas

def copiar(texto):
    for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"]):
        if shutil.which(cmd[0]):
            try:
                subprocess.run(cmd, input=texto, text=True, check=True, timeout=5,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            except Exception:
                pass
    return False


def colar():
    for cmd in (["wl-paste", "--no-newline"], ["xclip", "-selection", "clipboard", "-o"]):
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0:
                return r.stdout
    raise Parar("Não consegui ler a área de transferência (precisa de wl-paste ou xclip).")


def abrir(alvo):
    if shutil.which("xdg-open"):
        subprocess.Popen(["xdg-open", str(alvo)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def pasta_downloads():
    if os.environ.get("DEMO_DOWNLOADS"):
        return Path(os.environ["DEMO_DOWNLOADS"])
    if shutil.which("xdg-user-dir"):
        r = subprocess.run(["xdg-user-dir", "DOWNLOAD"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip() and Path(r.stdout.strip()) != Path.home():
            return Path(r.stdout.strip())
    return Path.home() / "Downloads"


# ------------------------------------------------------------------ estado

def pasta_atual():
    if not ATUAL.exists():
        raise Parar("Nenhuma análise começada. Rode: python demo.py nova REUNIAO.txt")
    p = Path(ATUAL.read_text(encoding="utf-8").strip())
    if not p.exists():
        raise Parar(f"A pasta {p} não existe mais. Comece de novo: python demo.py nova REUNIAO.txt")
    return p


def partes(p):
    return sorted(x.stem.split("-")[1] for x in (p / "saida" / "partes").glob("parte-*.md"))


def modo(p):
    """'unica' = extração da reunião inteira; 'partes' = reunião longa (ou análise antiga): por parte + 2.5."""
    arq = p / "modo.txt"
    return arq.read_text(encoding="utf-8").strip() if arq.exists() else "partes"


def ordem(p):
    privacidade = ["privacidade"] if (p / "sigilosos.txt").exists() else []
    return privacidade + ["1", "checkpoint", "2"] + (["2.5"] if modo(p) == "partes" else []) + ["3", "4"]


def etapa_atual(p):
    """Deduz a etapa pelos arquivos (o passo.py só deixa na pasta o que passou na validação)."""
    if (p / "sigilosos.txt").exists() and not (p / "privado" / "mapa.json").exists():
        return "privacidade", None
    nns = partes(p)
    for nn in nns:
        if not (p / "skill1" / f"preparada-parte-{nn}.md").exists():
            return "1", nn
    if not ((p / ".checkpoint-ok").exists() or (p / "fatias").exists()):
        return "checkpoint", None
    if modo(p) == "partes":
        for nn in nns:
            if not (p / f"extracao-parte-{nn}.md").exists():
                return "2", nn
    for etapa, arq in (("2", "extracao-reconciliada.md"), ("3", "consolidacao.json"),
                       ("4", "levantamento-requisitos.md")):
        if etapa == "2" and modo(p) == "partes":
            etapa = "2.5"
        if not (p / arq).exists():
            return etapa, None
    return "fim", None


def chave(etapa, nn):
    return "2-parte" if etapa == "2" and nn else etapa


def pedido(etapa, nn):
    hab, texto, _ = PEDIDOS[chave(etapa, nn)]
    return f"@{hab} {texto.format(nn=nn)}"


def pasta_envio(p, etapa, nn):
    d = p / "enviar" / PEDIDOS[chave(etapa, nn)][2].format(nn=nn)
    if etapa == "1":  # o passo.py põe todas as partes juntas; aqui cada parte tem a sua pasta
        d.mkdir(parents=True, exist_ok=True)
        for a in [p / "saida" / "partes" / f"parte-{nn}.md"] + sorted(p.glob("roteiro.*")) + sorted(p.glob("glossario.*")):
            shutil.copy(a, d / a.name)
    return d


def progresso(p, etapa):
    """Linha do tipo: ✔ Preparação  ▶ Checkpoint  · Extração ..."""
    seq = ordem(p)
    atual = len(seq) if etapa == "fim" else seq.index(etapa)
    itens = []
    for i, e in enumerate(seq):
        if i < atual:
            itens.append(VERDE("✔ " + NOMES[e]))
        elif i == atual:
            itens.append(NEGRITO(AZUL("▶ " + NOMES[e])))
        else:
            itens.append(CINZA("· " + NOMES[e]))
    return "  ".join(itens)


def marcas_pendentes(p):
    prep = (p / "transcricao-preparada.md").read_text(encoding="utf-8")
    return re.findall(r"\[VERIFICAR[^\]]*\]|\[CONFIRMADO:[^\]]*\?\s*\]", prep)


def instruir(p, abrir_pasta=True):
    """Mostra o que fazer agora e deixa o pedido copiado."""
    etapa, nn = etapa_atual(p)
    print("\n" + "─" * 70)
    print(progresso(p, etapa))
    print()
    if etapa == "fim":
        docx = p / "levantamento-requisitos.docx"
        print(VERDE(NEGRITO("✅ PRONTO: documento de requisitos gerado e conferido.")))
        print(f"   {p / 'levantamento-requisitos.md'}")
        if docx.exists():
            print(f"   {docx}")
        print(f"   Conferência: {p / 'validacao.md'}")
        reais = p / "levantamento-requisitos-nomes-reais.md"
        if reais.exists():
            print(f"   Com os nomes reais (só para uso interno): {reais}")
        return
    if etapa == "privacidade":
        print(NEGRITO("🔒 PRIVACIDADE: você preenche (sem Gemini). Nada foi enviado ainda."))
        print("   1. participantes.md: troque cada 'A confirmar' pelo papel da pessoa, ex.: Diretor Comercial (Empresa X)")
        print("   2. sigilosos.txt: tire o '# ' das sugestões que forem sigilosas (empresas, clientes, pessoas de fora)")
        print("      e acrescente o que faltar. Nome de sistema que a análise precisa (ex.: SAP) normalmente fica.")
        print("   " + ("Os dois arquivos foram abertos. Edite, salve e aperte Enter aqui."
                       if AO_VIVO else "Depois rode: python demo.py"))
        return
    if etapa == "checkpoint":
        marcas = marcas_pendentes(p)
        print(NEGRITO("👤 CHECKPOINT: você revisa (sem Gemini)"))
        print(f"   transcricao-preparada.md: troque cada marca por [CONFIRMADO: termo], sem '?' ({len(marcas)} marca(s))")
        for m in marcas:
            print(f"        - {m}")
        if not (p / "sigilosos.txt").exists():  # análise antiga: papéis ainda são preenchidos aqui
            print("   participantes.md: troque cada 'A confirmar' pelo papel da pessoa")
        print("   " + ("O arquivo foi aberto. Edite (se houver marca), salve e aperte Enter aqui."
                       if AO_VIVO else "Depois rode: python demo.py"))
        return
    envio = pasta_envio(p, etapa, nn)
    txt = pedido(etapa, nn)
    copiou = copiar(txt)
    titulo = f"{NOMES[etapa]}" + (f": parte {nn} de {len(partes(p))}" if nn else "")
    print(NEGRITO(f"🤖 {titulo}"))
    print(f"   1. Gemini: conversa NOVA → Ctrl+V {'(pedido já copiado)' if copiou else ''}")
    print(f"        {AZUL(txt)}")
    print(f"   2. Arraste os arquivos da janela que abriu: {', '.join(a.name for a in sorted(envio.iterdir()))}")
    print("   3. " + ("Baixe o arquivo que o Gemini gerar. O resto é comigo."
                    if AO_VIVO else "Copie a resposta do Gemini e rode: python demo.py"))
    if abrir_pasta:
        abrir(envio)


# ------------------------------------------------------------------ comandos

def nova(args):
    if not args:
        raise Parar("Uso: python demo.py nova REUNIAO.txt [--nome \"Nome da reunião\"]")
    transcricao = Path(args[0]).expanduser().resolve()
    if not transcricao.exists():
        raise Parar(f"Arquivo não encontrado: {transcricao}")
    nome = args[args.index("--nome") + 1] if "--nome" in args else transcricao.stem
    slug = re.sub(r"[^\w\-]+", "-", nome.lower()).strip("-")[:60] or "analise"
    p = EXECUCOES / slug
    if p.exists():
        raise Parar(f"Já existe {p}.\nApague a pasta (rm -r {p.relative_to(RAIZ)}) ou use outro --nome.")
    r = subprocess.run([sys.executable, str(PASSO), "0", str(transcricao), "--nome", nome, "--pasta", str(p)],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout + r.stderr)
        raise Parar("A etapa 0 falhou (veja acima).")
    ok = r.stdout.splitlines()[0] if r.stdout else ""
    print(VERDE("✔ Etapa 0 (script): ") + ok.replace("OK: ", "").split(". Saída")[0])
    EXECUCOES.mkdir(exist_ok=True)
    ATUAL.write_text(str(p), encoding="utf-8")
    return p


def privacidade(p):
    faltam = re.findall(r"^\|\s*([^|]+?)\s*\|\s*\d+\s*\|\s*A confirmar\s*\|", (p / "participantes.md").read_text(encoding="utf-8"), re.M)
    if faltam:
        raise Parar(f"Falta o papel de: {', '.join(faltam)} (participantes.md). Preencha, salve e "
                    + ("aperte Enter de novo." if AO_VIVO else "rode python demo.py de novo."))
    cod, saida = rodar_passo(p, ["anonimizar"])
    if cod != 0:
        raise Parar("A anonimização falhou (veja acima).")
    print(VERDE("✔ Transcrição anonimizada no seu computador. Os originais ficaram em privado/ (nunca anexe)."))
    instruir(p)


def checkpoint(p):
    marcas = marcas_pendentes(p)
    if marcas:
        raise Parar(f"Ainda há {len(marcas)} marca(s) para resolver em transcricao-preparada.md: {', '.join(marcas)}\n"
                    "Troque por [CONFIRMADO: termo], sem '?', salve e "
                    + ("aperte Enter de novo." if AO_VIVO else "rode python demo.py de novo."))
    rodar_passo(p, ["checkpoint"])
    print(VERDE("✔ Checkpoint registrado."))
    instruir(p)


def rodar_passo(p, args):
    r = subprocess.run([sys.executable, str(PASSO)] + args + ["--pasta", str(p)],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    saida = r.stdout + r.stderr
    # mostra só o resultado da conferência; as instruções de "próximo passo" quem dá é o demo.py
    for linha in saida.splitlines():
        if linha.startswith((">>> PRÓXIMO", ">>> CHECKPOINT", ">>> PRONTO", "!!!")):
            break
        if "passo.py" in linha or not linha.strip() or linha.startswith("Não achei os dois"):
            continue
        linha = linha.replace("**", "")
        if linha.startswith("Resolvedor") and ("OK: 0 " in linha or "não resolvidas" in linha):
            continue  # 0 = etapa sem citações novas; "não resolvidas" = o ❌ logo abaixo já mostra os trechos
        if linha.startswith("Pontos-chave: OK: recorte"):
            linha = re.sub(r"Pontos-chave: OK: recorte com (\d+) de (\d+) blocos \((\d+%) do texto\); (\d+) .*",
                           r"✂️  Recorte-chave: \1 de \2 falas (\3 do texto); \4 ponto(s)-chave sem citação para a Skill 3 resolver", linha)
        if linha.startswith(("Resolvedor", "Validador")):
            linha = re.sub(r"Resolvedor: OK: (\d+) evidências resolvidas.*", r"🔗 \1 citações ligadas a falas reais", linha)
            linha = re.sub(r"Validador \(([^)]*)\): (Resultado: )?", r"🔎 Conferência (\1): ", linha)
        print("   " + linha.strip())
    return r.returncode, saida


def processar(p, arquivos):
    etapa, nn = etapa_atual(p)
    if etapa == "fim":
        instruir(p)
        return
    if etapa == "checkpoint":
        checkpoint(p)
        return
    if etapa == "privacidade":
        privacidade(p)
        return

    arquivos = [Path(a).expanduser() for a in arquivos]  # "~/..." entre aspas não é expandido pelo shell
    faltando = [str(a) for a in arquivos if not a.is_file()]
    if faltando:
        raise Parar("Arquivo não encontrado: " + ", ".join(faltando)
                    + "\nDica: digite o começo do nome e aperte Tab para o terminal completar.")
    textos = [a.read_text(encoding="utf-8") for a in arquivos] if arquivos else [colar()]
    texto = "\n\n".join(textos)
    if not texto.strip():
        raise Parar("A resposta está vazia. Copie (ou baixe) a resposta do Gemini e tente de novo.")
    if texto.strip() == pedido(etapa, nn):
        raise Parar("O que está copiado é o PEDIDO. Cole no Gemini, depois copie a RESPOSTA dele.")
    if texto.startswith("O script local apontou problemas"):
        raise Parar("O que está copiado é a CORREÇÃO. Cole na mesma conversa do Gemini e pegue a resposta nova.")
    marca = hashlib.sha1(texto.encode()).hexdigest()
    ultimo = p / ".demo-ultimo"
    if ultimo.exists() and ultimo.read_text() == marca:
        raise Parar("Essa resposta já foi processada. Pegue a resposta nova do Gemini.")
    ultimo.write_text(marca)

    # resposta em pedaços: guarda e espera o resto
    pedacos = p / "pedacos"
    pedacos.mkdir(exist_ok=True)
    for t in textos:
        (pedacos / f"{len(list(pedacos.iterdir())) + 1:02d}.txt").write_text(t, encoding="utf-8")
    todos = sorted(str(x) for x in pedacos.iterdir())
    ultima_linha = (texto.strip().splitlines() or [""])[-1].strip().strip("*`")
    if ultima_linha == "CONTINUA":
        print(AMARELO(f"⏸  Pedaço {len(todos)} guardado (o Gemini escreveu CONTINUA)."))
        print("   No Gemini, mande \"continue\" e pegue a próxima parte da resposta.")
        return

    nomes = ", ".join(a.name for a in arquivos) if arquivos else "resposta copiada"
    print(f"\n📥 {NOMES[etapa]}{f' parte {nn}' if nn else ''}: recebi {nomes}. Conferindo...")
    cod, saida = rodar_passo(p, [etapa] + ([nn] if nn else []) + todos)

    if "Não achei os dois arquivos" in saida:  # etapa 1: transcrição num arquivo e relatório em outro
        print(AMARELO("⏸  Falta o outro arquivo da resposta (a etapa 1 tem transcrição + relatório)."))
        print("   " + ("Baixe o outro arquivo." if AO_VIVO else "Pegue o outro e rode python demo.py com ele."))
        return
    shutil.rmtree(pedacos)

    if "!!! Deu erro" in saida:
        problemas = [l for l in (p / "correcao.txt").read_text(encoding="utf-8").splitlines()
                     if l.startswith(("- ", "| ERRO"))]
        print(VERMELHO(NEGRITO("❌ A conferência reprovou:")))
        for l in problemas[:8]:
            print(VERMELHO("   " + l))
        if len(problemas) > 8:
            print(VERMELHO(f"   ... e mais {len(problemas) - 8}"))
        print("\n   A mensagem de correção JÁ ESTÁ COPIADA: Ctrl+V na MESMA conversa do Gemini.")
        print("   " + ("Depois baixe o arquivo corrigido." if AO_VIVO else "Depois pegue a resposta nova e rode python demo.py."))
        return
    if cod != 0:
        raise Parar("O passo.py falhou (veja a mensagem acima).")
    print(VERDE("✔ Passou na conferência."))
    instruir(p)


# ------------------------------------------------------------------ modo ao vivo

def foto(pasta):
    out = {}
    for f in pasta.iterdir():
        try:
            if f.is_file():
                st = f.stat()
                out[f] = (st.st_mtime, st.st_size)
        except FileNotFoundError:
            pass  # arquivo temporário do navegador que sumiu no meio
    return out


def ao_vivo(p):
    global AO_VIVO
    AO_VIVO = True
    downloads = pasta_downloads()
    visto = foto(downloads)  # o que já estava lá antes não conta
    instruir(p)
    print(CINZA(f"\n   (acompanhando {downloads} · Enter = usar a resposta copiada · Ctrl+C = sair)"))
    checkpoint_aberto = False
    while True:
        etapa, _ = etapa_atual(p)
        if etapa == "fim":
            docx = p / "levantamento-requisitos.docx"
            abrir(docx if docx.exists() else p / "levantamento-requisitos.md")
            return
        if etapa in ("checkpoint", "privacidade") and checkpoint_aberto != etapa:
            if etapa == "privacidade":
                abrir(p / "participantes.md")
                abrir(p / "sigilosos.txt")
            else:
                abrir(p / "transcricao-preparada.md")
                if not (p / "sigilosos.txt").exists():
                    abrir(p / "participantes.md")
            checkpoint_aberto = etapa

        pronto, _, _ = select.select([sys.stdin], [], [], 1.0)
        if pronto:
            if not sys.stdin.readline():  # entrada fechada
                return
            try:
                processar(p, [])  # no checkpoint confere as edições; nas outras etapas usa o que está copiado
            except Parar as e:
                print(AMARELO(f"⚠  {e}"))
            visto = foto(downloads)
            continue
        if etapa in ("checkpoint", "privacidade"):
            continue

        agora = foto(downloads)
        novos = [f for f, (m, s) in agora.items()
                 if visto.get(f) != (m, s) and s > 0 and f.suffix.lower() in EXTENSOES]
        if not novos:
            visto = {f: v for f, v in agora.items()}
            continue
        time.sleep(0.8)  # espera o navegador terminar de gravar
        depois = foto(downloads)
        if any(depois.get(f) != agora[f] for f in novos):
            continue  # ainda gravando; olha de novo no próximo ciclo
        try:
            processar(p, sorted(novos, key=lambda f: agora[f][0]))
        except Parar as e:
            print(AMARELO(f"⚠  {e}"))
        visto = foto(downloads)


# ------------------------------------------------------------------ entrada

def main():
    args = sys.argv[1:]
    try:
        if args and args[0] in ("-h", "--help", "ajuda"):
            print(__doc__)
        elif args and args[0] == "nova":
            ao_vivo(nova(args[1:]))
        elif args and args[0] == "onde":
            instruir(pasta_atual())
        elif args:
            processar(pasta_atual(), args)
        else:
            ao_vivo(pasta_atual())
    except Parar as e:
        sys.exit(str(e))
    except KeyboardInterrupt:
        print("\nParei de acompanhar. Para continuar de onde parou: python demo.py")


if __name__ == "__main__":
    main()
