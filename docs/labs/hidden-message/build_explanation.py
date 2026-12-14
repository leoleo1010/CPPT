# -*- coding: utf-8 -*-
# Genera docs/labs/hidden-message/hidden-message_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py hidden-message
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

LAB_DIR = lab_dir("hidden-message")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("hidden-message", "hidden-message-topology")
OUT_PDF = os.path.join(LAB_DIR, "hidden-message_explanation.pdf")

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

story.append(P("Il messaggio nascosto &mdash; Explanation", "H1c"))
story.append(P("Ruolo: Penetration Tester &mdash; tier va (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("Lab id: hidden-message &middot; Difficolt&agrave;: Intermedio &middot; Durata stimata: ~1.5h-2h", "Meta"))
story.append(P("Lab component: lxr:net-perimeter (condiviso con &ldquo;Primo contatto&rdquo;, &ldquo;Come da "
               "manuale&rdquo;, &ldquo;Il linguaggio del rischio&rdquo;, &ldquo;La cassetta degli attrezzi&rdquo;, "
               "&ldquo;La copia di troppo&rdquo;, &ldquo;Oltre la cartella&rdquo; e &ldquo;Per procura&rdquo;)", "Meta"))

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
               "scope dichiarato verso Meridian (203.0.113.0/28). A differenza degli ultimi lab, qui compare un "
               "componente genuinamente nuovo: Nginx viene installato e configurato come reverse proxy pubblico su "
               "meridian-web01, in ascolto sulla porta 80 esposta a internet, e inoltra tutto il traffico ad Apache, "
               "che ora &mdash; Configure_Apache, esteso ancora, propriet&agrave; apache_http_listen impostata a "
               "127.0.0.1:8080 invece che a 80 &mdash; ascolta solo in locale e non &egrave; pi&ugrave; raggiungibile "
               "direttamente dall&#39;esterno. OpenSSH e MySQL restano esattamente come nei lab precedenti. "
               "L&#39;ordine di applicazione conta: Configure_Apache va eseguito prima di Configure_Nginx, perch&eacute; "
               "&egrave; Apache a lasciare libera la porta 80 spostandosi su 127.0.0.1:8080 &mdash; se Nginx venisse "
               "configurato per primo, troverebbe la porta 80 ancora occupata. &Egrave; la prima volta in questo tier "
               "che un host ha due server HTTP in catena invece di uno solo: proprio questa catena &egrave; il punto "
               "del lab, non una singola applicazione.", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(Spacer(1, 10))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: il team infrastrutture di Meridian ha messo Nginx davanti ad Apache per "
    "migliorare le prestazioni del sito; questa &egrave; la verifica di sicurezza richiesta prima di confermare la "
    "modifica in produzione &mdash; nessun riferimento ai lab precedenti, nessun collegamento alla loro trama. Solo "
    "l&#39;infrastruttura di rete &egrave; condivisa (sezione 2).",
    "<b>Difficolt&agrave; per scelta deliberata</b>: tutti i lab precedenti riguardavano un singolo server che si "
    "fidava troppo di un input. Qui il problema non &egrave; in nessuno dei due server preso singolarmente, ma nel "
    "fatto che non sono d&#39;accordo tra loro su dove finisce una richiesta e dove inizia la successiva &mdash; un "
    "modello mentale nuovo, anche se la procedura per dimostrarlo &egrave; meccanicamente semplice.",
    "<b>Pura identificazione, zero exploitation</b>: il lab si considera risolto nel momento stesso in cui si "
    "dimostra il disaccordo tra i due server &mdash; esattamente come nel lab PortSwigger di riferimento, che si "
    "considera superato alla stessa condizione, senza alcun passo di intrusione successivo.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "Componente genuinamente nuovo, per una volta: Install_Nginx e Configure_Nginx non sono un&#39;estensione di "
    "qualcosa che c&#39;era gi&agrave; &mdash; sono software diverso, con un ruolo diverso (proxy pubblico, non "
    "applicazione) da quello che Apache ha sempre avuto in questo ambiente.",
    "Configure_Apache, gi&agrave; esteso in &ldquo;Oltre la cartella&rdquo; e &ldquo;Per procura&rdquo;, viene "
    "esteso una terza volta: cambia solo il bind (da pubblico a solo-locale), nessun nuovo contenuto pubblicato.",
    "Nessuna nuova VM: entrambi i server restano sulla stessa macchina, meridian-web01 &mdash; coerente con la "
    "linea gi&agrave; seguita in questo progetto di non far crescere l&#39;infrastruttura quando non serve.",
]))
story.append(P("Sul tool", "H3c"))
story.extend(bullets([
    "Nessun nuovo tool per l&#39;attaccante: Burp Suite Community, gi&agrave; incluso in questa Kali, basta &mdash; "
    "solo Repeater, usato per&ograve; in un modo mai visto nei lab precedenti: mandare due volte la stessa richiesta "
    "sulla stessa connessione, invece di leggere una singola risposta.",
    "Due impostazioni di Repeater, non una, sono necessarie. &ldquo;Update Content-Length&rdquo; va disattivata "
    "&mdash; non perch&eacute; il valore scritto sia sbagliato (il corpo &egrave; esattamente 6 byte, quindi "
    "Content-Length: 6 &egrave; gi&agrave; corretto e un ricalcolo non lo cambierebbe), ma perch&eacute; altrimenti "
    "Burp aggiungerebbe un a capo finale dopo la G, cambiando il byte contrabbandato da &ldquo;G&rdquo; a "
    "&ldquo;G\\r\\n&rdquo; e sporcando la prova.",
    "&ldquo;Enable HTTP/1 connection reuse&rdquo; (Settings &rarr; Tools &rarr; Repeater) va attivata: di default "
    "Burp apre una connessione TCP nuova a ogni Send, quindi i due invii finirebbero su due connessioni diverse, la "
    "G orfana resterebbe appesa a una connessione gi&agrave; chiusa, e la prova fallirebbe in silenzio, facendo "
    "concludere erroneamente che il sito non &egrave; vulnerabile. Non basta Connection: keep-alive nella "
    "richiesta: &egrave; Burp a decidere se riusare la connessione.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda", "Risposta"]),
    body_row(["1",
              "Nella seconda risposta che hai ricevuto, scrivi il nome del metodo che compare nel messaggio di "
              "errore del server.",
              "FLAG{GPOST}"]),
    body_row(["2", "La risposta di errore rivela quale dei due server ha davvero elaborato la richiesta malformata. "
                   "Quale valore ha l&#39;header Server in quella risposta?",
              "FLAG{Apache/2.4.18 (Ubuntu)}"]),
    body_row(["3",
              "Questo disaccordo permette al back-end di eseguire contenuto che l&#39;utente non ha mai davvero "
              "inviato in quella forma. Quale propriet&agrave; della CIA triad viene violata, diversa da "
              "Confidentiality e Availability gi&agrave; viste negli altri lab?",
              "FLAG{INTEGRITY}"]),
]
story.append(make_table(flag_rows, [14 * mm, 108 * mm, 48 * mm]))
story.append(P("<i>Flag 1: &egrave; accettata qualunque risposta che soddisfi la regola di verifica descritta "
               "nella lab solution; la forma qui sopra &egrave; un esempio corretto.</i>", "Bodyc"))
story.append(Spacer(1, 8))
story.append(P("Obiettivo 4 &mdash; consegna scritta (non una flag)", "H3c"))
story.append(P("&ldquo;Scrivi un report di massimo 20 righe, minimo 5, sull&#39;impatto reale di quello che hai "
               "dimostrato. Nel testo devi nominare esplicitamente la tecnica e la sua variante. Il report deve "
               "dire: cosa hai osservato sulla macchina, perch&eacute; succede, cosa otterrebbe un attaccante in un "
               "sistema in produzione, quale propriet&agrave; di sicurezza viene violata e come si rimedia. Non "
               "riportare la procedura passo per passo: serve l&#39;impatto, non il come si fa.&rdquo;", "Bodyc"))
story.append(P("Griglia di correzione (un punto per criterio, sufficienza 4 su 6):", "Bodyc"))
story.extend(bullets([
    "Nomina esplicitamente la tecnica e la variante: HTTP request smuggling, CL.TE.",
    "Spiega la causa: front-end e back-end non concordano su dove finisce la richiesta perch&eacute; uno segue "
    "Content-Length e l&#39;altro Transfer-Encoding.",
    "Riporta la prova osservata: GPOST, 501 Not Implemented, Server: Apache/2.4.18 (Ubuntu).",
    "Almeno due conseguenze in produzione fra: furto della richiesta di un altro utente con i suoi cookie, "
    "aggiramento dei controlli del front-end, avvelenamento della cache.",
    "Indica la propriet&agrave; violata (integrit&agrave;) e perch&eacute;.",
    "Propone un rimedio: rifiutare le richieste che portano entrambi gli header, HTTP/2 end-to-end, stesso parser "
    "sui due livelli.",
]))
story.append(P("<i>Due regole: fuori formato (meno di 5 righe o pi&ugrave; di 20) &mdash; consegna non valida, "
               "qualunque sia il punteggio. Criterio 1 obbligatorio &mdash; senza il nome della tecnica il report "
               "non &egrave; sufficiente nemmeno con 5 punti sugli altri criteri.</i>", "Bodyc"))
story.append(P("Mappatura ECSF: Task T1 &ldquo;Identify, analyse and assess technical and organisational "
               "cybersecurity vulnerabilities&rdquo; + T8 &ldquo;Deploy penetration testing tools and test "
               "programs&rdquo; &middot; Skill S8 &ldquo;Use penetration testing tools effectively&rdquo; + S9 "
               "&ldquo;Conduct technical analysis and reporting&rdquo; + S10 &ldquo;Decompose and analyse systems to "
               "identify weaknesses and ineffective controls&rdquo; &middot; Knowledge K5 &ldquo;Computer networks "
               "security&rdquo; + K10 &ldquo;Computer systems vulnerabilities&rdquo;.", "Bodyc"))
story.append(P("Perch&eacute; questi obiettivi", "H3c"))
story.extend(bullets([
    "<b>Flag 1 (il disaccordo)</b>: dimostrare concretamente che front-end e back-end leggono la stessa identica "
    "richiesta in modo diverso &mdash; T1/T8/S10, il cuore tecnico di questo lab: decomporre il comportamento di due "
    "sistemi distinti per trovare dove divergono, non analizzarne uno solo.",
    "<b>Flag 2 (chi ha risposto davvero)</b>: non fermarsi al primo segnale di successo, ma confermare con un "
    "secondo dato indipendente quale dei due server ha effettivamente processato la richiesta smugglata &mdash; "
    "S9, analisi tecnica che non si accontenta di un solo indizio.",
    "<b>Flag 3 (la severit&agrave;)</b>: lo stesso ragionamento comparativo gi&agrave; esercitato altrove, qui "
    "applicato a un angolo diverso &mdash; non la lettura di un dato (Confidentiality) n&eacute; il blocco di un "
    "servizio (Availability), ma la possibilit&agrave; di far eseguire al back-end qualcosa che l&#39;utente non ha "
    "mai scritto in quella forma.",
    "<b>Obiettivo 4 (il report)</b>: per la prima volta in questo tier, una consegna che non si chiude con una "
    "stringa da incollare, ma con un giudizio scritto sull&#39;impatto &mdash; S9 nella sua forma pi&ugrave; "
    "diretta, dato che riportare un finding a chi decide &egrave; parte del lavoro tanto quanto trovarlo.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Host", "OS", "Install", "Configure"]),
    body_row(["meridian-web01", "Ubuntu Server 22.04 LTS", "Install_Nginx (versione 1.18.0, quella di Ubuntu 22.04; "
               "Apache gi&agrave; installato nei lab precedenti)",
               "Configure_Nginx (reverse proxy pubblico sulla porta 80, inoltra a 127.0.0.1:8080) + "
               "Configure_Apache (esteso ancora: propriet&agrave; apache_http_listen impostata a 127.0.0.1:8080, "
               "nessun nuovo contenuto pubblicato)"]),
    body_row(["attacker", "Kali Linux 2026.x", "- (Burp Suite Community gi&agrave; in Kali)", "-"]),
]
story.append(make_table(tool_rows, [28 * mm, 32 * mm, 38 * mm, 72 * mm]))
story.append(Spacer(1, 8))
story.extend(bullets([
    "Nginx &egrave; davvero nuovo: a differenza delle ultime Configure_Apache, qui serve un Install_* vero e "
    "proprio, perch&eacute; il pacchetto non era mai stato installato su meridian-web01.",
    "Configure_Apache resta solo Configure: cambia un parametro di ascolto, non installa nulla n&eacute; pubblica "
    "contenuto nuovo.",
    "Nessuna modifica a OpenSSH o MySQL: restano esattamente come configurati nei lab precedenti.",
]))

story.append(P("6. Playbook section", "H2c"))
pb_rows = [
    head_row(["Host", "Ruolo", "Tipo", "Descrizione"]),
    body_row(["meridian-web01", "Install_Nginx", "Install",
               "Installa Nginx (versione 1.18.0, quella di Ubuntu 22.04) e lo blocca con apt-mark hold."]),
    body_row(["meridian-web01", "Configure_Nginx", "Configure",
               "Configura Nginx come reverse proxy pubblico sulla porta 80: inoltra ogni richiesta a "
               "127.0.0.1:8080, dove risponde solo Apache. Nginx determina la fine di una richiesta dall&#39;header "
               "Content-Length, e valida comunque la sequenza chunked, rifiutando con 400 quella malformata. "
               "Lascia passare l&#39;header Server del back-end (proxy_pass_header Server)."]),
    body_row(["meridian-web01", "Configure_Apache", "Configure",
               "Esteso ancora: la propriet&agrave; apache_http_listen cambia da 80 (pubblico) a 127.0.0.1:8080 "
               "(solo locale) &mdash; oltre alla riga Listen, cambia anche la porta del sito di default; nessun "
               "contenuto nuovo pubblicato. Apache, come da specifica, privilegia Transfer-Encoding quando entrambi "
               "gli header sono presenti &mdash; la stessa richiesta pu&ograve; quindi essere letta in due modi "
               "diversi dai due server."]),
]
story.append(make_table(pb_rows, [26 * mm, 30 * mm, 24 * mm, 90 * mm]))
story.append(Spacer(1, 6))
story.append(P("<i>L&#39;ordine conta: Configure_Apache va applicato prima di Configure_Nginx &mdash; &egrave; "
               "Apache a lasciare libera la porta 80 spostandosi su 127.0.0.1:8080; se Nginx venisse configurato "
               "per primo, la porta 80 sarebbe ancora occupata.</i>", "Bodyc"))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Ricognizione", "H3c"))
story.append(code_block([
    "nmap -Pn -p- --min-rate 2000 203.0.113.10",
    "PORT     STATE SERVICE",
    "22/tcp   open  ssh",
    "80/tcp   open  http",
    "3306/tcp open  mysql",
    "",
    "curl -sI http://203.0.113.10/ | head -8",
    "HTTP/1.1 200 OK",
    "Content-Type: text/html",
    "Content-Length: 1870",
    "Connection: keep-alive",
    "Server: Apache/2.4.18 (Ubuntu)",
]))
story.append(P("Due annotazioni gi&agrave; da qui: un MySQL esposto sulla 3306 (ereditato dagli altri lab del tier, "
               "il firewall del router lo lascia passare su tutto il /28 &mdash; rumore da annotare nel report, "
               "non da inseguire) e un Apache 2.4.18, del 2016. La porta 8080 NON risulta aperta: il back-end non "
               "&egrave; raggiungibile direttamente dall&#39;esterno.", "Bodyc"))

story.append(P("2. Mappatura dell&#39;applicazione", "H3c"))
story.append(code_block([
    "curl -s http://203.0.113.10/robots.txt",
    "gobuster dir -u http://203.0.113.10 -w /usr/share/wordlists/dirb/common.txt -x php,bak,txt",
]))
story.append(P("Qui non salta fuori niente di interessante &mdash; ed &egrave; importante scriverlo nel report: "
               "significa che la falla non sta nei contenuti e va cercata nel comportamento del trasporto. &Egrave; "
               "il passo che insegna a non archiviare il bersaglio come &ldquo;solo un Apache vecchio&rdquo;.",
               "Bodyc"))

story.append(P("3. Riconoscere la catena, non solo il software", "H3c"))
story.append(P("Il passo chiave, facile da saltare: non basta leggere l&#39;header Server di una risposta normale, "
               "va confrontato con quello delle risposte che l&#39;applicazione NON genera. Si manda una richiesta "
               "che nessun server accetta, con una riga di richiesta malformata:", "Bodyc"))
story.append(code_block([
    "python3 - <<'FINE'",
    "import socket",
    "s = socket.create_connection((\"203.0.113.10\", 80), 5); s.settimeout(5)",
    "s.sendall(b\"@@@ / HTTP/1.1\\r\\nHost: 203.0.113.10\\r\\n\\r\\n\")",
    "print(s.recv(2048).decode(\"utf-8\", \"replace\").split(\"\\r\\n\\r\\n\")[0])",
    "FINE",
    "",
    "HTTP/1.1 400 Bad Request",
    "Server: nginx/1.18.0 (Ubuntu)",
    "Date: Wed, 09 Dec 2026 11:27:12 GMT",
    "Content-Type: text/html",
    "Content-Length: 166",
    "Connection: close",
]))
story.append(P("Una richiesta malformata non viene mai inoltrata: la respinge il primo programma che la legge. La "
               "firma di questa risposta &egrave; quindi quella di chi sta davanti. Due firme diverse dalla stessa "
               "porta &mdash; Apache sulle risposte applicative (passo 1), nginx sugli errori di protocollo (qui) "
               "&mdash; significa due programmi in catena, nginx davanti e Apache dietro. Le risposte normali "
               "mostrano comunque Apache perch&eacute; nginx lascia passare l&#39;header Server del back-end invece "
               "di sostituirlo. Altri segnali da citare come parte dello stesso riflesso: header Via, come viene "
               "trattato X-Forwarded-For se lo manda il client, differenze nell&#39;ordine degli header.", "Bodyc"))

story.append(P("4. Da &ldquo;c&#39;&egrave; un reverse proxy&rdquo; a &ldquo;provo lo smuggling&rdquo;", "H3c"))
story.append(P("Regola di metodo: ogni volta che front-end e back-end sono due software diversi, si testa il "
               "disaccordo su dove finisce il corpo. Due soli modi esistono per dichiarare la lunghezza, "
               "Content-Length e Transfer-Encoding: chunked. Se i due server scelgono regole diverse, il pezzo di "
               "differenza resta nel buffer del back-end e si incolla davanti alla richiesta successiva. Prima "
               "per&ograve; si fa la prova che non danneggia nessuno, quella a tempo &mdash; con un socket, non "
               "con curl: se si passa -H &ldquo;Transfer-Encoding: chunked&rdquo; a curl, &egrave; curl stesso a "
               "ricodificare il corpo in chunk per conto suo, e il corpo che arriva al server non &egrave; pi&ugrave; "
               "quello scritto nel comando.", "Bodyc"))
story.append(code_block([
    "python3 - <<'FINE'",
    "import socket, time",
    "s = socket.create_connection((\"203.0.113.10\", 80), 5); s.settimeout(70)",
    "t = time.time()",
    "s.sendall(b\"POST / HTTP/1.1\\r\\nHost: 203.0.113.10\\r\\n\"",
    "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;b\"Content-Length: 6\\r\\nTransfer-Encoding: chunked\\r\\n\\r\\n1\\r\\nA\\r\\n\")",
    "try:",
    "&nbsp;&nbsp;&nbsp;&nbsp;r = s.recv(200).decode(\"utf-8\", \"replace\").split(\"\\r\\n\")[0]",
    "&nbsp;&nbsp;&nbsp;&nbsp;print(r or \"chiusa senza risposta\")",
    "except Exception as e:",
    "&nbsp;&nbsp;&nbsp;&nbsp;print(\"nessuna risposta:\", type(e).__name__)",
    "print(\"%.1f s\" % (time.time() - t))",
    "FINE",
    "",
    "(dopo 60,0 s di silenzio: connessione chiusa senza risposta)",
]))
story.append(P("Il controllo che rende la prova significativa: la stessa identica richiesta ma senza l&#39;header "
               "Transfer-Encoding riceve un 200 OK da Apache in meno di un decimo di secondo.", "Bodyc"))
story.append(code_block([
    "Content-Length: 6, corpo 1\\r\\nA\\r\\n, senza Transfer-Encoding &rarr; 200 OK immediato",
    "Content-Length: 6, corpo 1\\r\\nA\\r\\n, con&nbsp;&nbsp;&nbsp;&nbsp;Transfer-Encoding &rarr; 60 s e connessione chiusa",
]))
story.append(P("Il corpo &egrave; lungo esattamente 6 byte, quindi Content-Length &egrave; soddisfatto; ma come "
               "sequenza chunked &egrave; un pezzo valido senza il chunk terminatore &ldquo;0&rdquo;. Chi legge il "
               "corpo con Content-Length considera la richiesta completa; chi lo legge come chunked resta in "
               "attesa del terminatore che non arriver&agrave; mai. L&#39;attesa di un minuto &egrave; la prova che "
               "nei due livelli la stessa richiesta viene letta in due modi diversi.", "Bodyc"))
story.append(P("Precisione: dal lato client non si pu&ograve; stabilire se a restare in attesa sia nginx o Apache, "
               "perch&eacute; allo scadere del minuto la connessione viene chiusa senza corpo di risposta (n&eacute; "
               "408 n&eacute; 504). La sonda mostra l&#39;anomalia; chi la attribuisce &egrave; il passo 5, dove la "
               "risposta contrabbandata arriva firmata Apache. Da citare anche: la sonda canonica di PortSwigger "
               "(Content-Length: 4 con corpo 1\\r\\nA\\r\\nX) su questo bersaglio riceve invece un 400 Bad Request "
               "immediato, firmato Server: nginx/1.18.0 (Ubuntu) &mdash; nginx valida da s&eacute; il corpo chunked "
               "e rifiuta la sequenza malformata. Questo 400 non significa &ldquo;non vulnerabile&rdquo;: con un "
               "corpo chunked valido (come sopra) la stessa catena resta vulnerabile.", "Bodyc"))
story.append(P("Nota di condotta: in un incarico vero questa prova si fa prima di quella del passo 5, perch&eacute; "
               "non lascia niente appeso sulla connessione del back-end.", "Bodyc"))

story.append(P("5. Conferma con risposte differenziate &mdash; Flag 1", "H3c"))
story.extend(bullets([
    "Nel browser di Burp si apre una pagina qualunque del sito.",
    "In Proxy &rarr; HTTP history si prende la GET /, tasto destro &rarr; Send to Repeater.",
    "Si sostituisce la richiesta con quella sotto.",
    "Ingranaggio accanto a Send: si toglie la spunta a &ldquo;Update Content-Length&rdquo;.",
]))
story.append(code_block([
    "POST / HTTP/1.1",
    "Host: 203.0.113.10",
    "Connection: keep-alive",
    "Content-Type: application/x-www-form-urlencoded",
    "Content-Length: 6",
    "Transfer-Encoding: chunked",
    "",
    "0",
    "",
    "G",
]))
story.append(P("<b>Attenzione, il passo che fa fallire la prova se saltato</b>: Settings (ingranaggio in alto a "
               "destra) &rarr; Tools &rarr; Repeater &rarr; spuntare &ldquo;Enable HTTP/1 connection reuse&rdquo;. "
               "Di default Burp apre una connessione TCP nuova a ogni Send: i due invii finirebbero su due "
               "connessioni diverse, la G orfana resterebbe appesa a una connessione gi&agrave; chiusa, e la "
               "seconda risposta sarebbe un normalissimo 200 &mdash; portando a concludere, erroneamente, che il "
               "sito non &egrave; vulnerabile. Non basta Connection: keep-alive nella richiesta: &egrave; Burp a "
               "decidere se riusare la connessione.", "Bodyc"))
story.append(P("Send una prima volta: HTTP/1.1 200 OK, la home del sito, nessun segno dell&#39;attacco. Send una "
               "seconda volta senza toccare niente:", "Bodyc"))
story.append(code_block([
    "HTTP/1.1 501 Not Implemented",
    "Date: Wed, 09 Dec 2026 13:19:12 GMT",
    "Content-Type: text/html; charset=iso-8859-1",
    "Content-Length: 282",
    "Connection: keep-alive",
    "Server: Apache/2.4.18 (Ubuntu)",
    "Allow: POST,OPTIONS,GET,HEAD",
    "",
    "&lt;!DOCTYPE HTML PUBLIC &quot;-//IETF//DTD HTML 2.0//EN&quot;&gt;",
    "&lt;html&gt;&lt;head&gt;",
    "&lt;title&gt;501 Not Implemented&lt;/title&gt;",
    "&lt;/head&gt;&lt;body&gt;",
    "&lt;h1&gt;Not Implemented&lt;/h1&gt;",
    "&lt;p&gt;GPOST&nbsp;&nbsp;not supported for current URL.&lt;br /&gt;",
    "&lt;/p&gt;",
    "&lt;hr&gt;",
    "&lt;address&gt;Apache/2.4.18 (Ubuntu) Server at localhost Port 8080&lt;/address&gt;",
    "&lt;/body&gt;&lt;/html&gt;",
]))
story.append(P("Meccanica sui byte: nginx segue Content-Length: 6, prende 0\\r\\n\\r\\nG e considera la richiesta "
               "finita, G compresa, e inoltra tutto ad Apache. Apache segue Transfer-Encoding, legge il chunk "
               "&ldquo;0&rdquo; come terminatore immediato, risponde, e lascia la G non consumata sulla "
               "connessione. Al secondo invio Apache legge G + POST / HTTP/1.1 e ottiene GPOST / HTTP/1.1 &mdash; "
               "un metodo che non esiste &rarr; FLAG{GPOST}.", "Bodyc"))
story.append(P("Verifica della risposta", "H3c"))
story.append(P("Il metodo che compare nell&#39;errore &egrave; formato dai byte contrabbandati dal client seguiti "
               "dal POST della richiesta successiva: chi contrabbanda G ottiene GPOST, chi contrabbanda X ottiene "
               "XPOST. &Egrave; corretta qualunque risposta della forma &lt;lettere&gt;POST, purch&eacute; sia "
               "quella effettivamente restituita dal server nella seconda risposta: la flag non dipende dal byte "
               "scelto, ma dall&#39;aver davvero spezzato la richiesta in due.", "Bodyc"))
story.append(P("Alternativa automatica da citare: l&#39;estensione Burp &ldquo;HTTP Request Smuggler&rdquo;, che "
               "fa da sola sia la prova a tempo del passo 4 sia quella differenziata di questo passo.", "Bodyc"))

story.append(P("6. Attribuzione &mdash; Flag 2", "H3c"))
story.append(P("Dalla risposta contrabbandata si leggono due cose: Server: Apache/2.4.18 (Ubuntu), e nella pagina "
               "di errore &lt;address&gt;Apache/2.4.18 (Ubuntu) Server at localhost Port 8080&lt;/address&gt; "
               "(Apache si firma &ldquo;at localhost&rdquo; perch&eacute; nginx gli inoltra Host: localhost, non "
               "&egrave; un errore di configurazione del laboratorio). Non &egrave; nginx che si &egrave; "
               "lamentato: la richiesta ha attraversato il proxy ed &egrave; arrivata al back-end reale. Confronto "
               "diretto con il Server: nginx/1.18.0 (Ubuntu) gi&agrave; osservato al passo 3, sulla stessa porta 80 "
               "&rarr; FLAG{Apache/2.4.18 (Ubuntu)}.", "Bodyc"))

story.append(P("7. Impatto &mdash; Flag 3", "H3c"))
story.append(P("Il laboratorio si ferma alla prova, ma il report deve dire cosa diventa in produzione: farsi "
               "arrivare la richiesta di un altro utente con i suoi cookie di sessione, aggirare i controlli del "
               "front-end (percorsi che nginx blocca e Apache no), avvelenare la cache se davanti c&#39;&egrave; una "
               "CDN. Non si legge alcun dato riservato (Confidentiality) n&eacute; si rende indisponibile alcun "
               "servizio (Availability): il back-end esegue, come se fosse l&#39;inizio di una richiesta "
               "legittima, un contenuto che nessun utente ha mai davvero digitato &mdash; una corruzione del "
               "significato della richiesta, non della sua riservatezza o disponibilit&agrave; &rarr; "
               "FLAG{INTEGRITY}.", "Bodyc"))

story.append(P("8. Rimedi", "H3c"))
story.extend(bullets([
    "Rifiutare le richieste che portano sia Content-Length sia Transfer-Encoding.",
    "HTTP/2 end-to-end tra front-end e back-end.",
    "Lo stesso parser HTTP sui due livelli, cos&igrave; che non possano leggere la stessa richiesta in due modi "
    "diversi.",
]))

story.append(P("Riepilogo del finding", "H3c"))
story.append(P("Nginx e Apache, messi in catena su meridian-web01, non sono d&#39;accordo su come determinare dove "
               "finisce una richiesta HTTP: il primo segue Content-Length, il secondo privilegia Transfer-Encoding "
               "quando entrambi gli header sono presenti. Una singola richiesta, scritta apposta per sfruttare "
               "questo conflitto, basta a far s&igrave; che un frammento scelto dall&#39;attaccante si fonda con "
               "l&#39;inizio della richiesta successiva sulla stessa connessione &mdash; dimostrato qui in modo "
               "innocuo (un metodo HTTP inesistente), ma lo stesso meccanismo, lasciato cos&igrave; com&#39;&egrave;, "
               "potrebbe in teoria essere usato per manipolare le richieste di altri utenti che condividono la "
               "stessa connessione verso il back-end. Il finding va corretto non aggiungendo controlli applicativi, "
               "ma eliminando l&#39;ambiguit&agrave; stessa: configurare Nginx ed Apache perch&eacute; rifiutino "
               "entrambi, invece di tollerarle diversamente, le richieste che specificano sia Content-Length sia "
               "Transfer-Encoding.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
