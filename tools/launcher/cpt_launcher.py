#!/usr/bin/env python3
"""Launcher del sito CPT: serve il sito in locale e accende i lab sul banco WSL.

Avvio: doppio clic sull'icona "CPT" del desktop (pythonw cpt_launcher.py), oppure
    python tools/launcher/cpt_launcher.py [--no-browser]
Apre il browser su http://127.0.0.1:8765/. Nella pagina di un lab, sezione Ambiente,
"Avvia ambiente virtuale" chiama POST /api/ambiente/avvia: il launcher lancia
~/lab-ansible-base/cpt/avvia.sh <lab> dentro WSL (containerlab + Ansible, un lab alla volta)
e, quando il lab e' pronto, apre le shell delle macchine, il sito del lab, Burp se la
soluzione lo usa e la vista TopoViewer in VS Code (estensione vscode-topoviewer).
"Ferma ambiente virtuale" chiama POST /api/ambiente/ferma: il launcher chiude le shell del lab
e lancia cpt/ferma.sh <lab> (spegne e cancella le macchine del lab: il prossimo avvio le ricrea).

Flag dei lab con ambiente: POST /api/flag {lab, n, risposta} le controlla qui (flag_check.py,
regole con soli hash in flag_rules.json, che non si serve al browser), solo se l'ambiente di
quel lab e' acceso e pronto e al massimo TENTATIVI_MAX tentativi al minuto per lab; le flag
risolte restano in %LOCALAPPDATA%\\cpt-launcher\\flag_risolte.json (GET /api/flag?lab=<lab>).

Solo da questo PC: ascolta su 127.0.0.1, accetta solo Host 127.0.0.1/localhost e, per le
richieste che accendono qualcosa, solo l'Origin del sito stesso.
Log: %LOCALAPPDATA%\\cpt-launcher\\launcher.log
"""
import base64
import http.server
import json
import mimetypes
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path
from urllib.parse import parse_qs

import flag_check

DISTRO = "Ubuntu-24.04"
PORTA = 8765
QUI = Path(__file__).resolve().parent
SITO = QUI.parent.parent / "src"
LOCALE = Path(os.environ.get("LOCALAPPDATA") or Path.home())
DATI = LOCALE / "cpt-launcher"
BURP_EXE = LOCALE / "Programs" / "BurpSuite" / "BurpSuite.exe"
CODE_CMD = LOCALE / "Programs" / "Microsoft VS Code" / "bin" / "code.cmd"
# lab la cui soluzione (PDF) usa Burp Suite
LAB_BURP = {"the-spare-copy", "beyond-the-folder", "by-proxy", "hidden-message", "blind-courier"}
NOME_LAB = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
ORIGINI = {f"http://127.0.0.1:{PORTA}", f"http://localhost:{PORTA}"}
SENZA_FINESTRA = 0x08000000     # CREATE_NO_WINDOW
NUOVA_CONSOLE = 0x00000010      # CREATE_NEW_CONSOLE
COLORI = {"attaccante": "Cyan", "router": "White", "macchina": "Magenta", "arbitro": "Yellow"}
TENTATIVI_MAX, TENTATIVI_FINESTRA = 10, 60    # tentativi di flag per lab, in secondi

_log_lock = threading.Lock()


def log(msg):
    riga = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    with _log_lock:
        try:
            with open(DATI / "launcher.log", "a", encoding="utf-8") as f:
                f.write(riga + "\n")
        except OSError:
            pass
    if sys.stdout:
        try:
            print(riga, flush=True)
        except (OSError, ValueError):
            pass


def wsl(comando, timeout=60):
    """Esegue un comando bash in WSL; ritorna (codice, stdout)."""
    try:
        r = subprocess.run(["wsl.exe", "-d", DISTRO, "-e", "bash", "-c", comando],
                           capture_output=True, timeout=timeout, creationflags=SENZA_FINESTRA)
    except (OSError, subprocess.TimeoutExpired) as e:
        log(f"wsl fallito: {comando[:80]}: {e}")
        return 1, ""
    return r.returncode, r.stdout.decode("utf-8", "replace")


class Banco:
    """Percorsi del banco in WSL e come li vede Windows."""

    def __init__(self):
        codice, out = wsl("echo $HOME", timeout=90)
        self.home = out.strip() if codice == 0 and out.strip().startswith("/") else None
        if self.home:
            self.wsl = f"{self.home}/lab-ansible-base"
            self.unc = Path(rf"\\wsl.localhost\{DISTRO}") / self.home.strip("/") / "lab-ansible-base"
            self.catalogo = Path(rf"\\wsl.localhost\{DISTRO}") / self.home.strip("/") / "catalogo" / "lab_CPPT"

    def lab_dir(self, lab):
        return self.unc / "cpt" / "labs" / lab


BANCO = None
_stato_lock = threading.Lock()
STATO = {"lab": None, "fase": "fermo", "azione": None, "passo": "", "passi": 0, "info": [], "saltati": [], "avvisi": [], "errore": "",
         "righe": [], "inizio": None, "fine": None, "aperto": [], "siti": []}
_cache = {}
_processi = {"inoltri": [], "finestre": []}


def aggiorna(**kw):
    with _stato_lock:
        STATO.update(kw)


def stato_copia():
    with _stato_lock:
        s = json.loads(json.dumps(STATO))
    if s["inizio"]:
        s["secondi"] = int((s["fine"] or time.time()) - s["inizio"])
    return s


def in_cache(chiave, durata, funzione):
    adesso = time.time()
    if chiave in _cache and adesso - _cache[chiave][0] < durata:
        return _cache[chiave][1]
    valore = funzione()
    _cache[chiave] = (adesso, valore)
    return valore


def labs_disponibili():
    if not BANCO or not BANCO.home:
        return []
    try:
        return sorted(p.parent.parent.name for p in BANCO.catalogo.glob("*/teatro/teatro.yaml")
                      if NOME_LAB.match(p.parent.parent.name))
    except OSError:
        return []


def labs_pronti():
    return [lab for lab in in_cache("disponibili", 30, labs_disponibili)
            if (BANCO.lab_dir(lab) / ".pronto").exists()]


def lab_acceso():
    """Nome del lab cpt acceso, None se nessuno, lista se piu' d'uno, False se WSL non risponde."""
    codice, out = wsl("docker ps --filter label=containerlab --format '{{.Label \"containerlab\"}}' | sort -u", 20)
    if codice != 0:
        return False
    accesi = [x[4:] for x in out.split() if x.startswith("cpt-")]
    return accesi[0] if len(accesi) == 1 else (accesi or None)


# --- flag dei lab con ambiente ----------------------------------------------------------------

_flag_lock = threading.Lock()
_tentativi = {}                  # lab -> istanti degli ultimi tentativi
_regole = {"mtime": None, "dati": {}}


def regole_flag():
    """flag_rules.json, riletto se cambia (dopo node tools/build_flags.js)."""
    try:
        mtime = flag_check.REGOLE.stat().st_mtime
        if mtime != _regole["mtime"]:
            _regole.update(dati=flag_check.carica(), mtime=mtime)
    except (OSError, ValueError) as e:
        log(f"flag_rules.json non leggibile: {e}")
    return _regole["dati"]


def flag_risolte():
    try:
        with open(DATI / "flag_risolte.json", encoding="utf-8") as f:
            dati = json.load(f)
        return dati if isinstance(dati, dict) else {}
    except (OSError, ValueError):
        return {}


def segna_risolta(lab, n):
    """Aggiunge la flag n del lab al file delle risolte; ritorna l'elenco del lab."""
    dati = flag_risolte()
    lista = sorted(set(dati.get(lab, [])) | {n})
    dati[lab] = lista
    tmp = DATI / "flag_risolte.json.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, indent=2)
    os.replace(tmp, DATI / "flag_risolte.json")
    return lista


def ambiente_su(lab):
    """"su", "occupato" (avvio o arresto in corso) o "spento": lo stato si rilegge, senza cache."""
    with _stato_lock:
        if STATO["fase"] in ("avvio", "arresto"):
            return "occupato"
    if lab_acceso() == lab and (BANCO.lab_dir(lab) / ".pronto").exists():
        return "su"
    return "spento"


def prova_flag(lab, n, risposta):
    """(codice HTTP, risposta JSON) per un tentativo sulla flag n (da 0) del lab."""
    regole = regole_flag().get(lab)
    if not regole or not 0 <= n < len(regole):
        return 404, {"codice": "sconosciuta", "errore": f"flag sconosciuta: {lab} {n + 1}"}
    stato = ambiente_su(lab)
    if stato != "su":
        return 409, {"codice": stato, "errore": "l'ambiente del lab non e' acceso"}
    with _flag_lock:
        adesso = time.time()
        recenti = [t for t in _tentativi.get(lab, []) if adesso - t < TENTATIVI_FINESTRA]
        if len(recenti) >= TENTATIVI_MAX:
            _tentativi[lab] = recenti
            attesa = int(TENTATIVI_FINESTRA - (adesso - recenti[0])) + 1
            return 429, {"codice": "troppi", "attesa": attesa, "errore": f"troppi tentativi: riprova tra {attesa} s"}
        _tentativi[lab] = recenti + [adesso]
        giusta = flag_check.controlla(regole_flag(), lab, n, risposta)
        risolte = segna_risolta(lab, n) if giusta else flag_risolte().get(lab, [])
    log(f"flag {lab} {n + 1}: {'giusta' if giusta else 'sbagliata'}")
    return 200, {"giusta": giusta, "risolte": risolte}


# --- finestre e processi di Windows -----------------------------------------------------------

def ps_testo(s):
    return "'" + str(s).replace("'", "''") + "'"


def apri_finestra(titolo, colore, righe, comando):
    """Finestra PowerShell con un riquadro informativo e poi la shell della macchina."""
    larghezza = max([len(r) for r in righe] + [44]) + 4
    script = [f"$host.ui.RawUI.WindowTitle = {ps_testo(titolo)}", "Write-Host ''",
              f"Write-Host {ps_testo('  ' + '=' * larghezza)} -ForegroundColor {colore}"]
    for i, r in enumerate(righe):
        c = colore if i == 0 or not r.startswith("!") else "DarkYellow"
        script.append(f"Write-Host {ps_testo('   ' + r.lstrip('!'))} -ForegroundColor {c}")
    script += [f"Write-Host {ps_testo('  ' + '=' * larghezza)} -ForegroundColor {colore}", "Write-Host ''", comando]
    codificato = base64.b64encode("\n".join(script).encode("utf-16-le")).decode()
    p = subprocess.Popen(["powershell.exe", "-NoExit", "-NoProfile", "-ExecutionPolicy", "Bypass",
                          "-EncodedCommand", codificato], creationflags=NUOVA_CONSOLE)
    _processi["finestre"].append(p.pid)
    return p.pid


def processo_vivo(pid, nome):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {int(pid)}", "/FO", "CSV", "/NH"], capture_output=True,
                             text=True, timeout=10, creationflags=SENZA_FINESTRA).stdout
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return False
    return nome.lower() in out.lower()


def chiudi_finestre():
    pids = set(_processi["finestre"])
    try:
        pids |= set(json.loads((DATI / "finestre.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    for pid in pids:
        if processo_vivo(pid, "powershell.exe"):
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True,
                           creationflags=SENZA_FINESTRA)
    _processi["finestre"] = []
    salva_finestre()


def salva_finestre():
    try:
        (DATI / "finestre.json").write_text(json.dumps(_processi["finestre"]), encoding="utf-8")
    except OSError:
        pass


def ferma_inoltri():
    for p in _processi["inoltri"]:
        try:
            p.terminate()
        except OSError:
            pass
    _processi["inoltri"] = []
    wsl("pkill -f '[c]pt/inoltro.py' || true", 20)


def avvia_inoltri(info):
    siti = []
    for s in info.get("siti", []):
        porta, (ip, porta_dest) = int(s["porta_locale"]), s["destinazione"]
        p = subprocess.Popen(["wsl.exe", "-d", DISTRO, "-e", "python3", f"{BANCO.wsl}/cpt/inoltro.py",
                              str(porta), str(ip), str(int(porta_dest))],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=SENZA_FINESTRA)
        _processi["inoltri"].append(p)
        locale = f"{s['schema']}://localhost:{porta}/"
        for _ in range(40):
            try:
                socket.create_connection(("127.0.0.1", porta), 0.5).close()
                break
            except OSError:
                time.sleep(0.25)
        else:
            log(f"inoltro {porta} non risponde")
        siti.append({"macchina": s["macchina"], "lab": s["url_lab"], "locale": locale})
    return siti


def burp_attivo():
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq BurpSuite*", "/FO", "CSV", "/NH"], capture_output=True,
                             text=True, timeout=10, creationflags=SENZA_FINESTRA).stdout
    except (OSError, subprocess.TimeoutExpired):
        return False
    return "burpsuite" in out.lower()


def apri_topoviewer(lab, info):
    richiesta = BANCO.unc / "cpt" / ".topoviewer-richiesta.json"
    try:
        richiesta.write_text(json.dumps({"topologia": info["topologia"], "quando": int(time.time() * 1000)}),
                             encoding="utf-8")
    except OSError as e:
        log(f"richiesta TopoViewer non scritta: {e}")
        return False
    # controllo da dentro WSL: la vista di Windows sui file di WSL puo' essere in ritardo
    for _ in range(8):
        time.sleep(1)
        codice, _ = wsl(f"test -e {BANCO.wsl}/cpt/.topoviewer-richiesta.json", 15)
        if codice != 0:
            log("TopoViewer: richiesta presa da una finestra di VS Code gia' aperta")
            return True
    # nessuna finestra di VS Code con l'estensione la prende: ne apro una sul lab, che la prende all'avvio
    if CODE_CMD.exists():
        subprocess.Popen(["cmd.exe", "/c", str(CODE_CMD), "--remote", f"wsl+{DISTRO}",
                          f"{BANCO.wsl}/cpt/labs/{lab}"], creationflags=SENZA_FINESTRA)
        log("TopoViewer: apro una finestra di VS Code sul lab")
        return True
    return False


def apri_tutto(lab):
    info = json.loads((BANCO.lab_dir(lab) / "lab.json").read_text(encoding="utf-8"))
    aperto = []
    siti = avvia_inoltri(info)
    siti_testo = [f"{s['lab']} -> dal PC: {s['locale']}" for s in siti]

    prima = len(_processi["finestre"])
    for m in info["macchine"]:
        ind = ", ".join(m["indirizzi"]) or "-"
        if m["ruolo"] == "attaccante":
            for k in (1, 2):
                righe = [f"ATTACCANTE {k}   {m['nome']} ({m['tipo']})",
                         f"IP {ind}   lab {info['nome']}"] + [f"sito {t}" for t in siti_testo]
                apri_finestra(f"CPT {lab} - ATTACCANTE {k} ({m['nome']})", COLORI["attaccante"], righe,
                              f"wsl.exe -d {DISTRO} -e docker exec -it -w {m['cartella']} {m['container']} bash")
        elif m["ruolo"] == "router":
            righe = [f"ROUTER   {m['nome']} ({m['tipo']})", f"IP {ind}",
                     "show interfaces | show ip route | show configuration"]
            apri_finestra(f"CPT {lab} - ROUTER ({m['nome']})", COLORI["router"], righe,
                          f"wsl.exe -d {DISTRO} -e docker exec -it {m['container']} su - vyos")
        else:
            righe = [f"{m['nome'].upper()}   {m['tipo']}", f"IP {ind}"]
            if m["servizi"]:
                righe.append(m["servizi"])
            righe.append(f"sei in {m['cartella']}")
            apri_finestra(f"CPT {lab} - {m['nome']}", COLORI["macchina"], righe,
                          f"wsl.exe -d {DISTRO} -e docker exec -it -w {m['cartella']} {m['container']} bash")
    t = f"cpt/labs/{lab}/cpt-{lab}.clab.yml"
    apri_finestra(f"CPT {lab} - ARBITRO (~/lab-ansible-base)", COLORI["arbitro"],
                  ["ARBITRO   banco di prova (WSL, ~/lab-ansible-base)",
                   f"!cpt/avvia.sh {lab}             riaccende e ricontrolla",
                   f"!cpt/avvia.sh {lab} --da-zero   rifa' le macchine",
                   f"!cpt/ferma.sh {lab}             spegne e cancella il lab",
                   f"!containerlab inspect -t {t}",
                   f"!less cpt/labs/{lab}/avvio.log     dettaglio dell'ultimo avvio"],
                  f"wsl.exe -d {DISTRO} --cd {BANCO.wsl}")
    salva_finestre()
    aperto.append(f"{len(_processi['finestre']) - prima} shell")

    for s in siti:
        webbrowser.open(s["locale"])
        aperto.append(f"sito {s['locale']}")
    if lab in LAB_BURP:
        if burp_attivo():
            aperto.append("Burp (era gia' aperto)")
        elif BURP_EXE.exists():
            subprocess.Popen([str(BURP_EXE)])
            aperto.append("Burp")
        else:
            aperto.append("Burp non trovato")
    if apri_topoviewer(lab, info):
        aperto.append("TopoViewer in VS Code")
    else:
        aperto.append("TopoViewer non aperto")
    return aperto, siti


# --- avvio e arresto di un lab ------------------------------------------------------------------

def esegui(lab, comando):
    """Lancia uno script del banco in WSL e porta in STATO le sue righe "@@"; ritorna il codice."""
    p = subprocess.Popen(["wsl.exe", "-d", DISTRO, "-e", "bash", "-c", comando], stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=SENZA_FINESTRA)
    righe = []
    for grezza in p.stdout:
        riga = grezza.decode("utf-8", "replace").rstrip()
        if riga.startswith("@@ "):
            tipo, _, testo = riga[3:].partition(" ")
            log(f"{lab}: {tipo} {testo}")
            with _stato_lock:
                if tipo == "passo":
                    STATO["passo"] = testo
                    STATO["passi"] += 1
                elif tipo in ("info", "salto", "avviso"):
                    STATO[{"info": "info", "salto": "saltati", "avviso": "avvisi"}[tipo]].append(testo)
                elif tipo == "errore":
                    STATO["errore"] = testo
        elif riga.strip():
            righe = (righe + [riga])[-25:]
            aggiorna(righe=righe)
    return p.wait()


def inizia(lab, azione, passo):
    aggiorna(lab=lab, fase=azione, azione=azione, passo=passo, passi=0, info=[], saltati=[], avvisi=[], errore="",
             righe=[], inizio=time.time(), fine=None, aperto=[], siti=[])


def fallita(lab, script, codice):
    with _stato_lock:
        STATO["errore"] = STATO["errore"] or f"{script} e' uscito con codice {codice}"
    aggiorna(fase="errore", fine=time.time())
    log(f"{lab}: errore (codice {codice})")


def lavora(lab, azione, da_zero=False):
    """"avvio": cpt/avvia.sh, poi shell, sito e strumenti. "arresto": chiude shell e inoltri del lab
    e lancia cpt/ferma.sh; Burp e browser restano aperti (in Burp puo' esserci lavoro da tenere)."""
    avvio = azione == "avvio"
    inizia(lab, azione, "Preparo l'avvio" if avvio else "Chiudo le shell del lab")
    log(f"{azione} {lab}{' da zero' if da_zero else ''}")
    try:
        acceso = None if avvio else lab_acceso()
        if acceso is None or acceso == lab:     # shell e inoltri aperti sono di questo lab
            chiudi_finestre()
            ferma_inoltri()
        script = "avvia.sh" if avvio else "ferma.sh"
        codice = esegui(lab, f"cd ~/lab-ansible-base && exec cpt/{script} {lab}" + (" --da-zero" if da_zero else ""))
        if codice != 0:
            return fallita(lab, script, codice)
        if avvio:
            aggiorna(passo="Apro shell, sito e strumenti")
            aperto, siti = apri_tutto(lab)
            aggiorna(fase="pronto", passo="Lab acceso", aperto=aperto, siti=siti, fine=time.time())
            log(f"{lab}: pronto ({', '.join(aperto)})")
        else:
            disco = os.environ.get("SystemDrive", "C:")
            libero = shutil.disk_usage(disco + "\\").free / 1e9
            with _stato_lock:
                STATO["info"].append(f"Disco {disco} libero {libero:.1f} GB".replace(".", ","))
            aggiorna(fase="fermato", passo="Lab fermato", fine=time.time())
            log(f"{lab}: fermato")
    except Exception as e:  # lo stato deve sempre uscire da "avvio" o "arresto"
        log(f"{lab}: eccezione {e!r}")
        aggiorna(fase="errore", errore=f"errore del launcher: {e}", fine=time.time())
    finally:
        _cache.pop("acceso", None)
        _cache.pop("pronti", None)


# --- server HTTP -------------------------------------------------------------------------------

class Gestore(http.server.BaseHTTPRequestHandler):
    server_version = "cpt-launcher"

    def log_message(self, fmt, *args):
        pass

    def host_valido(self):
        return self.headers.get("Host", "") in (f"127.0.0.1:{PORTA}", f"localhost:{PORTA}")

    def rispondi(self, codice, corpo, tipo="application/json; charset=utf-8"):
        dati = corpo if isinstance(corpo, bytes) else json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dati)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(dati)

    def do_GET(self):
        if not self.host_valido():
            return self.rispondi(403, {"errore": "host non ammesso"})
        percorso = self.path.split("?", 1)[0].split("#", 1)[0]
        if percorso == "/api/ambiente":
            return self.rispondi(200, {
                "disponibili": in_cache("disponibili", 30, labs_disponibili),
                "pronti": in_cache("pronti", 10, labs_pronti),
                "acceso": in_cache("acceso", 4, lab_acceso),
                "burp": sorted(LAB_BURP),
                "stato": stato_copia(),
            })
        if percorso == "/api/flag":     # flag gia' risolte di un lab
            lab = (parse_qs(self.path.split("?", 1)[1] if "?" in self.path else "").get("lab") or [""])[0]
            if not NOME_LAB.match(lab):
                return self.rispondi(400, {"codice": "lab", "errore": "lab non valido"})
            return self.rispondi(200, {"risolte": flag_risolte().get(lab, [])})
        if percorso == "/":
            self.send_response(302)
            self.send_header("Location", "/index.html")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        nome = percorso.lstrip("/")
        file = (SITO / nome).resolve()
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", nome) or file.parent != SITO.resolve() or not file.is_file():
            return self.rispondi(404, {"errore": "non trovato"})
        tipo = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        if tipo.startswith("text/") or tipo.endswith("javascript"):
            tipo += "; charset=utf-8"
        return self.rispondi(200, file.read_bytes(), tipo)

    def do_POST(self):
        if not self.host_valido() or self.headers.get("Origin") not in ORIGINI:
            return self.rispondi(403, {"errore": "origine non ammessa"})
        azione = {"/api/ambiente/avvia": "avvio", "/api/ambiente/ferma": "arresto", "/api/flag": "flag"}.get(self.path)
        if not azione:
            return self.rispondi(404, {"errore": "non trovato"})
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.rispondi(415, {"errore": "serve application/json"})
        try:
            lunghezza = int(self.headers.get("Content-Length", "0"))
            dati = json.loads(self.rfile.read(min(lunghezza, 4096)) or b"{}")
            lab, da_zero = str(dati.get("lab", "")), bool(dati.get("daZero"))
            if azione == "flag":
                n, risposta = dati.get("n"), str(dati.get("risposta", ""))[:1000]
        except (ValueError, AttributeError):
            return self.rispondi(400, {"errore": "richiesta non valida"})
        if azione == "flag":
            if not NOME_LAB.match(lab) or not isinstance(n, int) or isinstance(n, bool):
                return self.rispondi(400, {"codice": "richiesta", "errore": "richiesta non valida"})
            return self.rispondi(*prova_flag(lab, n, risposta))
        if not NOME_LAB.match(lab) or lab not in in_cache("disponibili", 30, labs_disponibili):
            return self.rispondi(404, {"errore": f"lab senza ambiente: {lab}"})
        with _stato_lock:
            if STATO["fase"] in ("avvio", "arresto"):
                return self.rispondi(409, {"errore": f"sto gia' lavorando su {STATO['lab']}: aspetta che finisca"})
            STATO.update(fase=azione, azione=azione, lab=lab)
        threading.Thread(target=lavora, args=(lab, azione, da_zero), daemon=True).start()
        return self.rispondi(202, {"ok": True})


def main():
    global BANCO
    DATI.mkdir(parents=True, exist_ok=True)
    try:
        if (DATI / "launcher.log").stat().st_size > 2_000_000:
            (DATI / "launcher.log").unlink()
    except OSError:
        pass
    url = f"http://127.0.0.1:{PORTA}/"
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), Gestore)
    except OSError:
        log("launcher gia' attivo: apro solo il sito")
        webbrowser.open(url)
        return
    BANCO = Banco()
    log(f"launcher su {url}, sito {SITO}, banco {BANCO.unc if BANCO.home else 'WSL non raggiungibile'}")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
