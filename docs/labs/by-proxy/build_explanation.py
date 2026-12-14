# -*- coding: utf-8 -*-
# Genera docs/labs/by-proxy/by-proxy_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py by-proxy
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                 Image, KeepTogether)
from reportlab.pdfbase.pdfmetrics import stringWidth

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from labdoc import lab_dir, diagram  # noqa: E402

LAB_DIR = lab_dir("by-proxy")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("by-proxy", "by-proxy-topology")
OUT_PDF = os.path.join(LAB_DIR, "by-proxy_explanation.pdf")

INK = colors.HexColor("#1a2332")
MUTED = colors.HexColor("#5b6685")
ACCENT = colors.HexColor("#c0392b")
LINE = colors.HexColor("#d8dde6")
PANEL = colors.HexColor("#f4f6f9")

styles = {
    "H1c": ParagraphStyle("H1c", fontName="Helvetica-Bold", fontSize=18, leading=22,
                           textColor=INK, spaceAfter=4),
    "Meta": ParagraphStyle("Meta", fontName="Helvetica", fontSize=9.5, leading=13,
                            textColor=MUTED, spaceAfter=2),
    "H2c": ParagraphStyle("H2c", fontName="Helvetica-Bold", fontSize=13.5, leading=17,
                           textColor=ACCENT, spaceBefore=14, spaceAfter=6),
    "H3c": ParagraphStyle("H3c", fontName="Helvetica-Bold", fontSize=10.5, leading=14,
                           textColor=INK, spaceBefore=8, spaceAfter=3),
    "Bodyc": ParagraphStyle("Bodyc", fontName="Helvetica", fontSize=9.7, leading=14,
                             textColor=INK, spaceAfter=6, alignment=TA_LEFT),
    "Bullet": ParagraphStyle("Bullet", fontName="Helvetica", fontSize=9.7, leading=14,
                              textColor=INK, leftIndent=12, bulletIndent=0, spaceAfter=4),
    "Caption": ParagraphStyle("Caption", fontName="Helvetica-Oblique", fontSize=8.5, leading=11,
                               textColor=MUTED, spaceBefore=3, spaceAfter=10),
    "CellHead": ParagraphStyle("CellHead", fontName="Helvetica-Bold", fontSize=9, leading=12,
                                textColor=colors.white),
    "Cell": ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.8, leading=12.5, textColor=INK),
    "CodeBlock": ParagraphStyle("CodeBlock", fontName="Courier", fontSize=8.3, leading=11.5,
                                 textColor=INK, backColor=PANEL, borderPadding=6,
                                 spaceBefore=4, spaceAfter=8),
}


def P(text, style="Bodyc"):
    return Paragraph(text, styles[style])


def bullets(items):
    out = []
    for it in items:
        out.append(Paragraph("&#8226;&nbsp;&nbsp;" + it, styles["Bullet"]))
    return out


def code_block(lines):
    text = "<br/>".join(l.replace(" ", "&nbsp;") for l in lines)
    return Paragraph(text, styles["CodeBlock"])


def fitted_image(path, max_w, max_h):
    from PIL import Image as PILImage
    iw, ih = PILImage.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    return Image(path, width=iw * ratio, height=ih * ratio)


def head_row(cols):
    return [Paragraph(c, styles["CellHead"]) for c in cols]


def body_row(cols):
    return [Paragraph(c, styles["Cell"]) for c in cols]


def make_table(data, col_widths, header_bg=ACCENT):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("GRID", (0, 0), (-1, -1), 0.6, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PANEL]),
    ]))
    return t


story = []

story.append(P("Per procura &mdash; Explanation", "H1c"))
story.append(P("Ruolo: Penetration Tester &mdash; tier va (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("Lab id: by-proxy &middot; Difficolt&agrave;: Intermedio &middot; Durata stimata: ~1.5h-2h", "Meta"))
story.append(P("Lab component: lxr:net-perimeter (condiviso con &ldquo;Primo contatto&rdquo;, &ldquo;Come da "
               "manuale&rdquo;, &ldquo;Il linguaggio del rischio&rdquo;, &ldquo;La cassetta degli attrezzi&rdquo;, "
               "&ldquo;La copia di troppo&rdquo; e &ldquo;Oltre la cartella&rdquo;)", "Meta"))

story.append(P("1. Schermata del lab (Avvia lab)", "H2c"))
story.append(P("Screenshot reale della pagina di briefing cos&igrave; come appare oggi in piattaforma (versione "
               "HTB-restyled). La pagina &egrave; un mock-up concettuale: non c&#39;&egrave; un ambiente live dietro. "
               "Come per i lab precedenti, nessun dato tecnico &egrave; gi&agrave; pronto da leggere nel testo: ogni "
               "finding deve emergere da un comando eseguito davvero (vedi sezione 7).", "Bodyc"))
story.append(fitted_image(SCREENSHOT, 160 * mm, 95 * mm))
story.append(Spacer(1, 10))

story.append(P("2. Infrastruttura", "H2c"))
story.append(P("Questo lab riusa interamente l&#39;ambiente di &ldquo;Primo contatto&rdquo; (stesso lxr:net-perimeter): "
               "stessi host (ansible-control, attacker, router, meridian-web01, meridian-dev01), stessa rete, stesso "
               "scope dichiarato verso Meridian (203.0.113.0/28). Nessuna nuova VM e nessun componente nuovo: "
               "Configure_Apache, gi&agrave; esteso in &ldquo;Oltre la cartella&rdquo;, viene esteso ancora per "
               "pubblicare il pulsante &ldquo;Verifica disponibilit&agrave; in negozio&rdquo; su ogni scheda "
               "prodotto, il piccolo gateway HTTP che gestisce la richiesta, e un pannello diagnostico interno su "
               "/magazzino-interno/, servito solo alle richieste che arrivano dalla macchina stessa &mdash; il "
               "secondo script CGI Python pubblicato dalla stessa configurazione, e Python 3 &egrave; gi&agrave; "
               "presente di default su Ubuntu Server 22.04, quindi non serve installare nessun nuovo pacchetto. Il "
               "gateway, raggiungibile su http://203.0.113.10/cgi-bin/stock-gateway.py, riceve nel parametro "
               "stockApi l&#39;indirizzo di un sistema di magazzino e lo contatta per conto del client, "
               "restituendone la risposta &mdash; OpenSSH e MySQL restano com&#39;erano; su Apache si pubblica "
               "questo secondo script.", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(Spacer(1, 10))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: lo scenario &egrave; una verifica indipendente prima del lancio della nuova "
    "funzione &ldquo;Verifica disponibilit&agrave; in negozio&rdquo; &mdash; nessun riferimento ai lab precedenti, "
    "nessun collegamento alla loro trama. Solo l&#39;infrastruttura di rete &egrave; condivisa (sezione 2).",
    "<b>Difficolt&agrave; per scelta deliberata</b>: a differenza di tutti i lab precedenti, qui non basta aggirare "
    "un solo controllo &mdash; il gateway applica due blacklist distinte e indipendenti (una sull&#39;host, una sul "
    "percorso), e ciascuna richiede una tecnica di bypass diversa dall&#39;altra.",
    "<b>Pura identificazione, zero exploitation</b>: raggiungere e leggere un pannello non previsto &egrave; analisi "
    "e reporting, non intrusione &mdash; nessuna azione che modifichi lo stato del sistema, coerente col tier va.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "Nessun componente nuovo: Configure_Apache, uno dei sette gi&agrave; su meridian-web01, viene esteso ancora "
    "&mdash; nessuna nuova VM, nessuna modifica di rete.",
    "Impronta minima: stesso principio gi&agrave; visto in &ldquo;Oltre la cartella&rdquo; &mdash; CGI &egrave; "
    "gi&agrave; attivo su Apache dal lab precedente, nessun nuovo Install_*.",
    "OpenSSH e MySQL invariati; Apache resta sulla porta 80, con un secondo script pubblicato oltre a quello di "
    "&ldquo;Oltre la cartella&rdquo;.",
]))
story.append(P("Sul tool", "H3c"))
story.extend(bullets([
    "Nessun nuovo tool per l&#39;attaccante: Burp Suite Community, gi&agrave; incluso in questa Kali, basta &mdash; "
    "Proxy e Repeater per intercettare e modificare la richiesta, Decoder per costruire la doppia codifica (stesso "
    "uso gi&agrave; fatto in &ldquo;Oltre la cartella&rdquo;, qui applicato a un percorso invece che a un filename).",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda", "Risposta"]),
    body_row(["1",
              "Scrivi il valore esatto del parametro stockApi con cui sei riuscito ad aprire il pannello interno.",
              "FLAG{http://127.1/magazzino-%2569nterno}"]),
    body_row(["2", "Una volta dentro il pannello interno, quale credenziale di servizio trovi esposta?",
              "FLAG{sk_stock_7f3a9c2b}"]),
    body_row(["3",
              "Se quell&#39;endpoint, oltre a leggere, avesse permesso anche di inondare di richieste un sistema "
              "interno, quale propriet&agrave; della CIA triad entrerebbe in gioco, oltre alla Confidentiality "
              "gi&agrave; persa qui?",
              "FLAG{AVAILABILITY}"]),
]
story.append(make_table(flag_rows, [14 * mm, 108 * mm, 48 * mm]))
story.append(P("<i>Flag 1: &egrave; accettata qualunque risposta che soddisfi la regola di verifica descritta "
               "nella lab solution; la forma qui sopra &egrave; un esempio corretto.</i>", "Bodyc"))
story.append(Spacer(1, 8))
story.append(P("Mappatura ECSF: Task T1 &ldquo;Identify, analyse and assess technical and organisational "
               "cybersecurity vulnerabilities&rdquo; + T8 &ldquo;Deploy penetration testing tools and test "
               "programs&rdquo; &middot; Skill S8 &ldquo;Use penetration testing tools effectively&rdquo; + S9 "
               "&ldquo;Conduct technical analysis and reporting&rdquo; + S10 &ldquo;Decompose and analyse systems to "
               "identify weaknesses and ineffective controls&rdquo; &middot; Knowledge K5 &ldquo;Computer networks "
               "security&rdquo; + K10 &ldquo;Computer systems vulnerabilities&rdquo;.", "Bodyc"))
story.append(P("Perch&eacute; questi obiettivi", "H3c"))
story.extend(bullets([
    "<b>Flag 1 (il doppio bypass)</b>: capire che due controlli indipendenti, pensati per sommarsi, possono essere "
    "aggirati uno alla volta con tecniche diverse &mdash; T1/T8/S8, il cuore tecnico di questo lab, qui esercitato su "
    "due livelli invece di uno.",
    "<b>Flag 2 (la credenziale esposta)</b>: decomporre il contenuto di una risposta per trovare un dato sensibile "
    "che non dovrebbe essere raggiungibile dall&#39;esterno, non limitarsi a confermare che il pannello risponde "
    "&mdash; S9/S10.",
    "<b>Flag 3 (la severit&agrave;)</b>: lo stesso ragionamento comparativo gi&agrave; esercitato altrove, qui "
    "applicato a un angolo diverso dell&#39;SSRF &mdash; l&#39;uso del server come tramite per colpire un sistema "
    "interno, non solo per leggerlo.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Host", "OS", "Install", "Configure"]),
    body_row(["meridian-web01", "Ubuntu Server 22.04 LTS", "- (Python 3 gi&agrave; presente di default)",
               "Configure_Apache (esteso ancora: pubblica il pulsante &ldquo;Verifica disponibilit&agrave; in "
               "negozio&rdquo; su ogni scheda prodotto, il gateway che inoltra lato server l&#39;URL ricevuto dal "
               "cliente dietro due blacklist indipendenti su host e percorso, e il pannello diagnostico interno "
               "/magazzino-interno/, servito solo in locale)"]),
    body_row(["attacker", "Kali Linux 2026.x", "- (Burp Suite Community gi&agrave; in Kali)", "-"]),
]
story.append(make_table(tool_rows, [28 * mm, 32 * mm, 38 * mm, 72 * mm]))
story.append(Spacer(1, 8))
story.extend(bullets([
    "Stesso principio gi&agrave; visto nelle altre Install_*: quando il pacchetto serve davvero ma &egrave; gi&agrave; "
    "sul sistema, non c&#39;&egrave; nessun nuovo Install_* da aggiungere.",
    "Configure_Apache resta solo Configure: pubblica un secondo script, non installa pacchetti.",
    "Nessuna modifica ai servizi esistenti: Apache continua a servire solo HTTP sulla porta 80, OpenSSH e MySQL "
    "restano esattamente come configurati nei lab precedenti.",
]))

story.append(P("6. Playbook section", "H2c"))
pb_rows = [
    head_row(["Host", "Ruolo", "Tipo", "Descrizione"]),
    body_row(["meridian-web01", "Configure_Apache", "Configure",
               "Pubblica il pulsante &ldquo;Verifica disponibilit&agrave; in negozio&rdquo; su ogni scheda "
               "prodotto, un secondo script CGI (oltre a quello di &ldquo;Oltre la cartella&rdquo;) che riceve nel "
               "parametro stockApi l&#39;indirizzo di un sistema di magazzino e lo contatta per conto del client, e "
               "un pannello diagnostico su /magazzino-interno/, servito solo alle richieste locali; due blacklist "
               "indipendenti (host, percorso) bloccano i tentativi pi&ugrave; ovvi ma non le forme equivalenti "
               "codificate diversamente, permettendo al gateway &mdash; e solo a lui &mdash; di raggiungere quel "
               "pannello."]),
]
story.append(make_table(pb_rows, [26 * mm, 36 * mm, 20 * mm, 88 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Ricognizione iniziale", "H3c"))
story.append(P("Prima di toccare Burp, una ricognizione rapida sull&#39;host stabilisce cosa c&#39;&egrave; davvero in "
               "ascolto e come il client scopre l&#39;esistenza del pannello interno &mdash; nessun dato tecnico &egrave; "
               "gi&agrave; pronto da leggere nel testo, ogni elemento qui sotto viene da un comando eseguito davvero:", "Bodyc"))
story.append(code_block([
    "$ nmap -sV 203.0.113.10",
    "22/tcp   open  ssh     OpenSSH 7.2p2 Ubuntu",
    "80/tcp   open  http    Apache httpd 2.4.18 ((Ubuntu))",
    "3306/tcp open  mysql   MySQL 5.7.17",
]))
story.append(P("Il file robots.txt, raggiungibile senza autenticazione, elenca i percorsi che il sito chiede ai "
               "crawler di non indicizzare &mdash; ed &egrave; proprio l&igrave;, non in un link visibile su "
               "nessuna pagina, che compare per la prima volta /magazzino-interno/:", "Bodyc"))
story.append(code_block([
    "$ curl http://203.0.113.10/robots.txt",
    "User-agent: *",
    "Disallow: /cgi-bin/",
    "Disallow: /legacy-build/",
    "Disallow: /magazzino-interno/",
]))
story.append(P("Un accesso diretto a quel percorso dall&#39;attaccante viene rifiutato subito:", "Bodyc"))
story.append(code_block([
    "$ curl -i http://203.0.113.10/magazzino-interno/",
    "HTTP/1.1 403 Forbidden",
    "",
    "Accesso non consentito",
]))
story.append(P("(il pannello risponde solo alle richieste che arrivano dalla macchina stessa &mdash; torner&agrave; "
               "pi&ugrave; avanti, quando sar&agrave; il gateway stesso a raggiungerlo per conto del client). La "
               "scheda di un prodotto qualsiasi contiene inoltre il modulo che il pulsante &ldquo;Verifica "
               "disponibilit&agrave; in negozio&rdquo; invia:", "Bodyc"))
story.append(code_block([
    "&lt;form class=\"magazzino\" method=\"post\" action=\"/cgi-bin/stock-gateway.py\"&gt;",
    "&lt;input type=\"hidden\" name=\"stockApi\"",
    "&nbsp;&nbsp;value=\"http://inventory.internal:9090/check?productId=1001\"&gt;",
]))
story.append(P("(i codici prodotto validi vanno da 1001 a 1005: tenda, zaino, sacco a pelo, scarponi, bastoncini). "
               "Inviando il modulo cos&igrave; com&#39;&egrave;, il gateway risponde 502 &ldquo;Sistema di magazzino "
               "non raggiungibile&rdquo; (il backend inventory.internal non esiste in questo teatro); accetta "
               "indifferentemente sia POST sia GET con lo stesso parametro stockApi.", "Bodyc"))
story.append(P("2. Avviare Burp Suite e passarci il browser", "H3c"))
story.append(P("Burp Suite Community &egrave; gi&agrave; installato su questa Kali. Si avvia, si accetta il progetto "
               "temporaneo e si apre il browser integrato di Burp &mdash; gi&agrave; configurato per passare dal "
               "proxy interno su 127.0.0.1:8080. Come nei lab precedenti, meridian-web01 serve solo HTTP sulla porta "
               "80 (la 443 &egrave; chiusa), quindi non serve generare n&eacute; fidare alcun certificato.", "Bodyc"))

story.append(P("3. Flag 1 &mdash; il doppio bypass", "H3c"))
story.append(P("Nel browser di Burp si visita la scheda di un prodotto e si clicca su &ldquo;Verifica "
               "disponibilit&agrave; in negozio&rdquo;: in questo teatro il sistema di magazzino inventory.internal "
               "non esiste, quindi la pagina risponde 502 &ldquo;Sistema di magazzino non raggiungibile&rdquo; "
               "&mdash; non &egrave; un guasto, serve solo a mostrare come &egrave; fatta la richiesta, visibile in "
               "Proxy &rarr; HTTP history (il gateway accetta sia POST sia GET, quindi si pu&ograve; lavorare in "
               "entrambi i modi da Repeater):", "Bodyc"))
story.append(code_block([
    "POST /cgi-bin/stock-gateway.py HTTP/1.1",
    "Content-Type: application/x-www-form-urlencoded",
    "",
    "stockApi=http://inventory.internal:9090/check?productId=1001",
]))
story.append(P("(valore mostrato in chiaro per leggibilit&agrave; &mdash; Burp lo visualizza percent-encoded, "
               "come lo manda davvero il browser nel corpo del modulo. I codici prodotto validi vanno da 1001 a "
               "1005). Si manda la richiesta a Repeater (Ctrl+R) e si prova il tentativo pi&ugrave; ovvio per "
               "raggiungere il server stesso:", "Bodyc"))
story.append(code_block(["stockApi=http://127.0.0.1/magazzino-interno"]))
story.append(P("Il gateway risponde 403 Forbidden, &ldquo;Sistema di magazzino non consentito.&rdquo;: rifiuta ogni "
               "richiesta il cui host sia letteralmente 127.0.0.1. Si prova allora una forma alternativa ma "
               "equivalente dello stesso indirizzo:", "Bodyc"))
story.append(code_block(["stockApi=http://127.1/magazzino-interno"]))
story.append(P("Questa volta la richiesta supera il primo controllo. Il gateway risolve il nome ricevuto e contatta "
               "l&#39;indirizzo risolto: 127.1 e 127.0.0.1 sono lo stesso indirizzo, ma solo il secondo compare "
               "nella lista dei vietati &mdash; il controllo guarda come &egrave; scritto l&#39;indirizzo, la "
               "connessione va dove quell&#39;indirizzo porta davvero. Arriva per&ograve; un errore diverso, 403 "
               "Forbidden &ldquo;Percorso non consentito.&rdquo;: il gateway rifiuta separatamente ogni percorso "
               "che contenga la stringa magazzino-interno in chiaro &mdash; i due messaggi distinti dicono quale "
               "dei due controlli ha bloccato la richiesta. Si apre Burp Decoder, si incolla magazzino-interno e si "
               "codifica come URL solo la lettera i subito dopo il trattino, ottenendo magazzino-%69nterno; inviato "
               "cos&igrave;, arriva di nuovo 403 Forbidden &ldquo;Percorso non consentito.&rdquo;: lo script legge il "
               "parametro con la libreria standard, che lo decodifica una volta &mdash; %69 diventa i prima che il "
               "controllo lo esamini, che lo vede quindi comunque in chiaro. Si torna in Decoder e si codifica una "
               "seconda volta la stessa porzione, ottenendo:", "Bodyc"))
story.append(code_block(["http://127.1/magazzino-%2569nterno"]))
story.append(P("Anche questo valore passa per la stessa libreria standard, che lo decodifica una volta sola: "
               "%2569 diventa %69, non la lettera i &mdash; il risultato &egrave; ancora un letterale con un segno "
               "percento, quindi la lista nera non trova la stringa magazzino-interno e lascia passare la "
               "richiesta. Solo a questo punto il gateway apre, come client HTTP interno, la connessione verso "
               "quell&#39;indirizzo: il server che la riceve decodifica a sua volta il percorso della richiesta "
               "&mdash; %69 diventa i &mdash; raggiungendo questa volta davvero /magazzino-interno. Il pannello sta "
               "sullo stesso web server, ma &egrave; servito solo alle richieste che arrivano dalla macchina "
               "stessa: chiamandolo direttamente dall&#39;attaccante (http://203.0.113.10/magazzino-interno/) si "
               "ottiene 403 Forbidden &mdash; il gateway, agendo dal server stesso, &egrave; l&#39;unica via per "
               "leggerlo. Si invia con Repeater e la Response (200 OK) mostra il pannello interno riservato al "
               "reparto IT &rarr; FLAG{http://127.1/magazzino-%2569nterno}.", "Bodyc"))

story.append(P("Verifica della risposta", "H3c"))
story.append(P("&Egrave; corretta qualunque risposta che superi davvero i due controlli del gateway, cio&egrave; "
               "che soddisfi tutte e tre queste condizioni, nell&#39;ordine in cui le applica la macchina:", "Bodyc"))
story.extend(bullets([
    "lo schema &egrave; http e l&#39;host, scritto in una forma diversa da quelle in lista nera, porta alla "
    "macchina stessa: una forma dell&#39;indirizzo di loopback (passano 127.1, 127.0.1, 127.0.0.2, 2130706433, "
    "0177.0.0.1; sono bloccate 127.0.0.1, localhost e [::1]), ma anche 0.0.0.0 (o solo 0) e l&#39;indirizzo del "
    "server, 203.0.113.10 &mdash; il pannello &egrave; protetto da Require local, che accetta anche le "
    "connessioni del server verso un proprio indirizzo;",
    "dopo UNA decodifica percent il percorso non contiene ancora la stringa magazzino-interno, altrimenti la "
    "seconda lista nera lo fermerebbe;",
    "dopo DUE decodifiche il percorso &egrave; /magazzino-interno.",
]))
story.append(P("Non conta quale lettera sia stata codificata due volte: magazzino-%2569nterno, "
               "magazz%2569no-interno, magazzino-inter%256eo e %256dagazzino-interno aprono tutte lo stesso "
               "pannello.", "Bodyc"))

story.append(P("4. Flag 2 &mdash; la credenziale esposta", "H3c"))
story.append(P("Nel pannello restituito compaiono diversi campi diagnostici, visibili solo a chi lo raggiunge dalla "
               "macchina stessa: lo stato del servizio, l&#39;indirizzo del sistema di magazzino configurato, "
               "l&#39;ora dell&#39;ultima sincronizzazione e, tra questi, una riga con il token usato dal gateway "
               "per autenticarsi all&#39;API reale del fornitore di magazzino:", "Bodyc"))
story.append(code_block(["Service token: sk_stock_7f3a9c2b"]))
story.append(P("Un token che dovrebbe restare solo lato server, mai esposto a chi semplicemente richiede una "
               "disponibilit&agrave; a magazzino &rarr; FLAG{sk_stock_7f3a9c2b}.", "Bodyc"))

story.append(P("5. Flag 3 &mdash; valutare la severit&agrave;", "H3c"))
story.append(P("L&#39;impatto osservato qui &egrave; di sola lettura: si perde Confidentiality (si raggiunge e si "
               "legge un pannello non previsto), ma Availability resta intatta &mdash; nessun sistema &egrave; stato "
               "reso indisponibile. La stessa pagina di PortSwigger sull&#39;SSRF segnala che un gateway di questo "
               "tipo pu&ograve; anche essere usato per colpire sistemi interni con un volume di richieste che da "
               "fuori non si potrebbe mai generare direttamente. Confrontando questo finding con quella variante, "
               "l&#39;attaccante potrebbe esaurire le risorse di un sistema interno fino a renderlo inutilizzabile "
               "per gli utenti legittimi: oltre alla Confidentiality gi&agrave; persa qui, verrebbe coinvolta anche "
               "l&#39;Availability &mdash; un angolo diverso di impatto rispetto al solo finding osservato in questo "
               "lab &rarr; FLAG{AVAILABILITY}.", "Bodyc"))

story.append(P("6. Riepilogo del finding", "H3c"))
story.append(P("Due controlli pensati per sommarsi sono stati aggirati uno alla volta, con tecniche diverse per "
               "ciascuno: una forma alternativa dell&#39;indirizzo per il primo, una doppia codifica per il secondo. "
               "Il risultato &egrave; che il server, agendo per conto del client, raggiunge un pannello interno mai "
               "pensato per essere accessibile dall&#39;esterno &mdash; qui limitato alla sola lettura di una "
               "credenziale, ma lo stesso meccanismo potrebbe in teoria essere diretto contro qualunque altro "
               "sistema raggiungibile dalla rete interna di meridian-web01. Il finding va corretto non aggiungendo "
               "altri controlli allo stesso gateway, ma eliminando la possibilit&agrave; per il client di scegliere "
               "liberamente l&#39;indirizzo di destinazione &mdash; ad esempio con una whitelist dei soli sistemi di "
               "magazzino legittimi, risolta per nome interno prima di qualunque confronto testuale.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
