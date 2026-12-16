#!/usr/bin/env python3
"""Controllo delle flag dei lab con ambiente virtuale, lato launcher.

Stessa logica di src/flagCheck.js (fcCheck), riscritta in Python: le regole sono in
tools/launcher/flag_rules.json, generato da tools/build_flags.js a partire da
tools/flag_answers.json, e contengono solo hash SHA-256 con sale (id del lab e numero
della flag). Il launcher non serve questo file al browser: chi usa il sito non vede
nemmeno gli hash e non puo' provare risposte fuori dalla pagina.

Prova: python tools/launcher/flag_check.py [regole.json]
(rifa' con questo codice le stesse prove di build_flags.js sui lab di flag_rules.json;
build_flags.js la lancia da solo prima di scrivere i file)
"""
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, unquote_plus

QUI = Path(__file__).resolve().parent
REGOLE = QUI / "flag_rules.json"
RISPOSTE = QUI.parent / "flag_answers.json"


def _hash(lab, idx, tipo, valore):
    return hashlib.sha256(f"{lab}#{idx + 1}|{tipo}:{valore}".encode("utf-8")).hexdigest()


def interno(data):
    """"  FLAG{ Abc }  " -> "abc"; None se manca la forma FLAG{...} (come fcInner)."""
    s = re.sub(r"\s+", " ", str(data or "").strip().lower())
    m = re.fullmatch(r"flag\{\s*([\s\S]*?)\s*\}", s)
    return m.group(1) if m and m.group(1) else None


def _risolvi(profondita, rel):
    """Percorso finale di open(base + rel), base profonda `profondita` cartelle (come fcResolve)."""
    parti = [f"d{i}" for i in range(profondita)]
    for seg in rel.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            if parti:
                parti.pop()
        else:
            parti.append(seg)
    return "/" + "/".join(parti)


def _inet_aton(h):
    """Come inet_aton: 1-4 parti decimali, ottali (0...) o esadecimali (0x...) (come fcInetAton)."""
    parti = h.split(".")
    if len(parti) > 4:
        return None
    nums = []
    for p in parti:
        if re.fullmatch(r"0x[0-9a-f]+", p):
            nums.append(int(p[2:], 16))
        elif re.fullmatch(r"0[0-7]*", p):
            nums.append(int(p, 8))
        elif re.fullmatch(r"[1-9][0-9]*", p):
            nums.append(int(p))
        else:
            return None
    n, val = len(nums), 0
    for i in range(n - 1):
        if nums[i] > 255:
            return None
        val += nums[i] * 256 ** (3 - i)
    if nums[-1] >= 256 ** (4 - (n - 1)):
        return None
    return val + nums[-1]


def _ip(n):
    return f"{n // 16777216}.{n // 65536 % 256}.{n // 256 % 256}.{n % 256}"


def _url(u):
    """Schema, host, porta e percorso (come fcSplitUrl)."""
    m = re.match(r"([a-z][a-z0-9+.-]*)://([^/?#]*)([^?#]*)", u)
    if not m:
        return None
    host, porta = re.sub(r"^.*@", "", m.group(2), count=1), ""
    if host.startswith("["):
        fine = host.find("]")
        host = host[1:fine] if fine > 0 else ""
    else:
        p = re.search(r":([0-9]*)\Z", host)
        if p:
            porta, host = p.group(1), host[:p.start()]
    return {"schema": m.group(1), "host": host, "porta": porta, "percorso": m.group(3)}


def controlla(regole, lab, idx, data):
    """True se la risposta soddisfa la regola della flag idx (0, 1, ...) del lab."""
    lista = regole.get(lab) or []
    regola = lista[idx] if isinstance(idx, int) and 0 <= idx < len(lista) else None
    v = interno(data)
    if not regola or v is None:
        return False

    def H(tipo, valore):
        return _hash(lab, idx, tipo, valore)

    if "eq" in regola:              # una delle risposte accettate
        return H("eq", v) in regola["eq"]
    if "suffix" in regola:          # lettere seguite da un suffisso fisso
        n = regola["n"]
        if len(v) <= n or not re.fullmatch(r"[a-z]+", v[:-n]):
            return False
        return H("suffix", v[-n:]) == regola["suffix"]
    if "traversal" in regola:       # parametro decodificato due volte, controllato in mezzo
        una = unquote_plus(v)
        if "../" in una:
            return False
        return H("path", _risolvi(regola["depth"], unquote(una).lower())) == regola["traversal"]
    if "local" in regola:           # URL verso il pannello che risponde solo alla macchina
        u = _url(unquote_plus(v))
        if not u or u["schema"] != "http" or not u["host"] or (u["porta"] and int(u["porta"]) != 80):
            return False
        if H("host", u["host"]) in regola["deny"]:
            return False
        ip = _inet_aton(re.sub(r"\.\Z", "", u["host"], count=1))
        if ip is None:
            return False
        if ip // 16777216 != 127 and ip != 0 and H("ip", _ip(ip)) not in regola["self"]:
            return False
        if not re.search(r"%(?!2f)[0-9a-f]{2}", u["percorso"]):
            return False
        return H("path", re.sub(r"/\Z", "", unquote(u["percorso"]).lower(), count=1)) == regola["local"]
    return False


def carica(path=REGOLE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def prova(path=REGOLE):
    """Le stesse prove di build_flags.js, con questo codice, sui lab di flag_rules.json."""
    regole = carica(path)
    with open(RISPOSTE, encoding="utf-8") as f:
        risposte = json.load(f)
    errori, fatte = [], 0

    def aspetta(lab, i, data, voluto):
        nonlocal fatte
        fatte += 1
        if controlla(regole, lab, i, data) != voluto:
            errori.append(f"{lab} flag {i + 1}: {data!r} " + ("rifiutata" if voluto else "accettata"))

    for lab in regole:
        lista = risposte[lab]
        if len(lista) != len(regole[lab]):
            errori.append(f"{lab}: flag_rules.json non allineato a flag_answers.json")
            continue
        rif = [e["accept"][0] if "accept" in e else e["reference"] for e in lista]
        for i, e in enumerate(lista):
            for a in e.get("accept") or [e["reference"]]:
                aspetta(lab, i, a, True)
            for a in e.get("pass", []):
                aspetta(lab, i, a, True)
            for a in e.get("fail", []):
                aspetta(lab, i, a, False)
            for j, r in enumerate(rif):
                if j != i:
                    aspetta(lab, i, r, False)
            for a in ("", "FLAG{}", interno(rif[i])):
                aspetta(lab, i, a, False)
    return errori, fatte, len(regole)


if __name__ == "__main__":
    errori, fatte, labs = prova(Path(sys.argv[1]) if len(sys.argv) > 1 else REGOLE)
    if errori:
        print("\n".join(errori))
        sys.exit(f"{len(errori)} errori nel controllo Python delle flag")
    print(f"flag_check.py: {labs} lab, {fatte} prove superate")
