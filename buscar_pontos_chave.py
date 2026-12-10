#!/usr/bin/env python3
"""
buscar_pontos_chave.py — depois da extração, separa só as partes-chave da reunião para as Skills 3 e 4.

A extração (Skill 2) é a única etapa que lê a reunião inteira. Daí em diante a IA recebe só o recorte-chave.md:
  1. as falas que a extração citou como evidência;
  2. os PONTOS-CHAVE NÃO COBERTOS: falas com número, prazo/data, negação forte ou decisão que nenhum item da
     extração citou. É a rede de segurança de "não ler tudo": a Skill 3 tem de dar destino a cada um
     (virar item, citando o bloco, ou ir para "pontos_descartados" com o motivo).

Sem IA: só regras fixas (expressões regulares), então o resultado é sempre o mesmo para a mesma entrada.

Uso:  python buscar_pontos_chave.py --preparada transcricao-preparada.md --extracao extracao-reconciliada.md
                                     [--saida recorte-chave.md]
      python buscar_pontos_chave.py --conferir consolidacao.json [--recorte recorte-chave.md]
          confere se todo ponto-chave não coberto ganhou destino no JSON (sai com código 1 se faltar algum)
Sem dependências externas.
"""

import argparse
import json
import re
import sys
from pathlib import Path

RE_BLOCO = re.compile(r"^\[(T-\d{3,4})\](?: \[([^\]]*)\])? ([^:\n]+): (.*)$", re.M)
RE_ID = re.compile(r"\bT-\d{3,4}\b")

NUM = (r"dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|quatorze|catorze|quinze|dezesseis|"
       r"dezessete|dezoito|dezenove|vinte|trinta|quarenta|cinquenta|sessenta|setenta|oitenta|noventa|cem|cento|"
       r"duzent\w+|trezent\w+|quatrocent\w+|quinhent\w+|mil|milhão|milhões|metade|dobro")
SINAIS = {
    "número": re.compile(rf"\d|\b({NUM})\b|por cento|%", re.I),
    "prazo/data": re.compile(
        r"\baté (o |a )?(dia|segunda|terça|quarta|quinta|sexta|sábado|domingo|amanhã|fim|final)|"
        r"\b(segunda|terça|quarta|quinta|sexta)(-feira)?\b|\bsemana\b|\bmês\b|\bhoras?\b|\bminutos?\b|"
        r"\b(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b|\bprazo",
        re.I),
    "negação": re.compile(r"\b(nunca|jamais|proibid\w*|nenhum\w*|nem)\b|"
                          r"\bnão (pode|vai|deve|tem|precisa|entra|quero|aceita|bloqueia|mostra)\b", re.I),
    "decisão": re.compile(r"\b(fechado|combinado|decidid\w*|registr\w+|pendência|fase dois|fase 2|mvp|"
                          r"fica (como|pra|para|registrado|assim|definido)|entra no|sai do|obrigatóri\w*|sempre)\b",
                          re.I),
}
MIN_CARACTERES = 20  # "Fechado." sozinho não diz o quê: o assunto está no bloco vizinho (já citado ou não)

TITULO_PONTOS = "## Pontos-chave não cobertos pela extração"


def ler_blocos(arq: Path):
    texto = arq.read_text(encoding="utf-8")
    cab = []
    for l in texto.splitlines():
        if RE_BLOCO.match(l):
            break
        if l.startswith(("Reunião:", "Participantes:", "Duração:")):
            cab.append(l)
    return cab, [(m.group(1), m.group(0), m.group(4)) for m in RE_BLOCO.finditer(texto)]


def sinais(fala):
    return [nome for nome, rx in SINAIS.items() if rx.search(fala)]


def recortar(preparada: Path, extracao: Path, saida: Path):
    cab, blocos = ler_blocos(preparada)
    citados = set(RE_ID.findall(extracao.read_text(encoding="utf-8")))
    pontos = []
    for bid, _, fala in blocos:
        if bid in citados or len(fala) < MIN_CARACTERES:
            continue
        s = sinais(fala)
        if s:
            pontos.append((bid, s))
    ids_pontos = {b for b, _ in pontos}
    manter = [(b, linha) for b, linha, _ in blocos if b in citados or b in ids_pontos]

    out = ["# Recorte-chave da reunião"] + cab + [
        f"Base: transcricao-preparada.md ({len(blocos)} blocos). Este recorte tem {len(manter)}: "
        f"{len(manter) - len(pontos)} citados pela extração e {len(pontos)} pontos-chave que nenhum item citou.",
        "<!-- Gerado por script (buscar_pontos_chave.py). Não renumerar. Falas fora do recorte não foram citadas "
        "nem têm número, prazo, negação forte ou decisão. -->",
        "",
        TITULO_PONTOS,
        "Falas com número, prazo/data, negação forte ou decisão que **nenhum item da extração citou**. Na Skill 3, "
        "cada uma precisa de destino: virar item (citando o bloco) ou entrar em `pontos_descartados` com o motivo.",
        "",
        "| Bloco | Sinal |",
        "|---|---|",
    ] + [f"| {b} | {', '.join(s)} |" for b, s in pontos] + ["", "## Falas", ""]
    anterior = None
    num = lambda b: int(b.split("-")[1])
    ordem = {b: i for i, (b, _, _) in enumerate(blocos)}
    for b, linha in manter:
        if anterior is not None and ordem[b] != ordem[anterior] + 1:
            out.append("[…]")
            out.append("")
        marca = "  ⟵ ponto-chave não coberto" if b in ids_pontos else ""
        out.append(linha + marca)
        out.append("")
        anterior = b
    saida.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    tam_prep = sum(len(l) for _, l, _ in blocos)
    tam_rec = sum(len(l) for _, l in manter)
    return len(blocos), len(manter), len(pontos), tam_rec / tam_prep if tam_prep else 0


def pontos_do_recorte(recorte: Path):
    texto = recorte.read_text(encoding="utf-8")
    trecho = texto.split(TITULO_PONTOS, 1)[1].split("## Falas", 1)[0] if TITULO_PONTOS in texto else ""
    return re.findall(r"^\| (T-\d{3,4}) \|", trecho, re.M)


def conferir(consolidacao: Path, recorte: Path):
    """Todo ponto-chave não coberto precisa aparecer no JSON: numa evidência ou em pontos_descartados."""
    dados = json.loads(consolidacao.read_text(encoding="utf-8"))
    presentes = set(RE_ID.findall(json.dumps(dados, ensure_ascii=False)))
    faltam = [p for p in pontos_do_recorte(recorte) if p not in presentes]
    descartes = dados.get("pontos_descartados", [])
    sem_motivo = [d.get("id", "?") for d in descartes if isinstance(d, dict) and not str(d.get("motivo", "")).strip()]
    return faltam, sem_motivo, len(pontos_do_recorte(recorte))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preparada", default="transcricao-preparada.md")
    ap.add_argument("--extracao", default="extracao-reconciliada.md")
    ap.add_argument("--saida", default="recorte-chave.md")
    ap.add_argument("--conferir", metavar="CONSOLIDACAO_JSON")
    ap.add_argument("--recorte", default="recorte-chave.md")
    a = ap.parse_args()
    if a.conferir:
        faltam, sem_motivo, total = conferir(Path(a.conferir), Path(a.recorte))
        if faltam or sem_motivo:
            print("# Pontos-chave sem destino")
            print(f"{len(faltam)} de {total} ponto(s)-chave não aparecem no consolidacao.json. Para cada bloco abaixo, "
                  "veja a fala no recorte-chave.md e: (a) se trouxer regra, critério, pendência, escopo ou contexto "
                  "ainda não registrado, inclua no lugar certo citando o bloco; (b) se não, inclua em "
                  "\"pontos_descartados\" com {\"id\": \"T-XXX\", \"motivo\": \"...\"}.")
            for p in faltam:
                print(f"- {p}: sem destino")
            for p in sem_motivo:
                print(f"- {p}: em pontos_descartados sem motivo")
            sys.exit(1)
        print(f"OK: os {total} pontos-chave não cobertos têm destino no consolidacao.json.")
        return
    n, m, p, frac = recortar(Path(a.preparada), Path(a.extracao), Path(a.saida))
    print(f"OK: recorte com {m} de {n} blocos ({frac:.0%} do texto); {p} ponto(s)-chave não coberto(s) pela extração.")


if __name__ == "__main__":
    main()
