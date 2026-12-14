# -*- coding: utf-8 -*-
# Genera docs/labs/the-spare-copy/the-spare-copy_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py the-spare-copy
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from labdoc import lab_dir, diagram  # noqa: E402

LAB_DIR = lab_dir("the-spare-copy")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("the-spare-copy", "the-spare-copy-topology")
OUT_PDF = os.path.join(LAB_DIR, "the-spare-copy_explanation.pdf")

INK = colors.HexColor("#1a2332")
MUTED = colors.HexColor("#5b6685")
ACCENT = colors.HexColor("#c0392b")
LINE = colors.HexColor("#d8dde6")
PANEL = colors.HexColor("#f4f6f9")

styles = {
    "H1c": ParagraphStyle("H1c", fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=INK, spaceAfter=4),
    "Meta": ParagraphStyle("Meta", fontName="Helvetica", fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=2),
    "H2c": ParagraphStyle("H2c", fontName="Helvetica-Bold", fontSize=13.5, leading=17, textColor=ACCENT, spaceBefore=14, spaceAfter=6),
    "H3c": ParagraphStyle("H3c", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=INK, spaceBefore=8, spaceAfter=3),
    "Bodyc": ParagraphStyle("Bodyc", fontName="Helvetica", fontSize=9.7, leading=14, textColor=INK, spaceAfter=6, alignment=TA_LEFT),
    "Bullet": ParagraphStyle("Bullet", fontName="Helvetica", fontSize=9.7, leading=14, textColor=INK, leftIndent=12, spaceAfter=4),
    "CellHead": ParagraphStyle("CellHead", fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=colors.white),
    "Cell": ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.8, leading=12.5, textColor=INK),
    "CodeBlock": ParagraphStyle("CodeBlock", fontName="Courier", fontSize=8.3, leading=11.5, textColor=INK,
                                 backColor=PANEL, borderPadding=6, spaceBefore=4, spaceAfter=8),
}


def P(text, style="Bodyc"):
    return Paragraph(text, styles[style])


def bullets(items):
    return [Paragraph("&#8226;&nbsp;&nbsp;" + it, styles["Bullet"]) for it in items]


def code_block(lines):
    return Paragraph("<br/>".join(l.replace(" ", "&nbsp;") for l in lines), styles["CodeBlock"])


def fitted_image(path, max_w, max_h):
    from PIL import Image as PILImage
    iw, ih = PILImage.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    return Image(path, width=iw * ratio, height=ih * ratio)


def head_row(cols):
    return [Paragraph(c, styles["CellHead"]) for c in cols]


def body_row(cols):
    return [Paragraph(c, styles["Cell"]) for c in cols]


def make_table(data, col_widths):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("GRID", (0, 0), (-1, -1), 0.6, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PANEL]),
    ]))
    return t


story = []

story.append(P("La copia di troppo &mdash; Explanation", "H1c"))
story.append(P("Ruolo: Penetration Tester &mdash; tier va (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("Lab id: the-spare-copy &middot; Difficolt&agrave;: Base &middot; Durata stimata: ~1h-1.5h", "Meta"))
story.append(P("Lab component: lxr:net-perimeter (condiviso con &ldquo;Primo contatto&rdquo;, &ldquo;Come da "
               "manuale&rdquo;, &ldquo;Il linguaggio del rischio&rdquo; e &ldquo;La cassetta degli "
               "attrezzi&rdquo;)", "Meta"))

story.append(P("1. Schermata del lab (Avvia lab)", "H2c"))
story.append(P("Screenshot reale della pagina di briefing cos&igrave; come appare oggi in piattaforma (versione "
               "HTB-restyled). La pagina &egrave; un mock-up concettuale: non c&#39;&egrave; un ambiente live dietro. "
               "Come per i lab precedenti, nessun dato tecnico &egrave; gi&agrave; pronto da leggere nel testo: ogni "
               "finding deve emergere da un comando eseguito davvero (vedi sezione 7).", "Bodyc"))
story.append(fitted_image(SCREENSHOT, 160 * mm, 95 * mm))
story.append(Spacer(1, 10))

story.append(P("2. Infrastruttura", "H2c"))
story.append(P("Questo lab riusa interamente l&#39;ambiente di &ldquo;Primo contatto&rdquo; (stesso "
               "lxr:net-perimeter): stessi host (ansible-control, attacker, router, meridian-web01, meridian-dev01), "
               "stessa rete, stesso scope dichiarato verso Meridian (203.0.113.0/28). Nessuna nuova VM e nessun "
               "componente nuovo: Configure_Apache, gi&agrave; configurato nei lab precedenti, viene esteso per "
               "pubblicare due artefatti lasciati per errore dal refactor del connettore PHP del catalogo prodotti "
               "&mdash; una entry in robots.txt e un file di backup &mdash; mentre OpenSSH e MySQL restano "
               "esattamente com&#39;erano. Il &ldquo;connettore del catalogo&rdquo; citato nel brief serviva la "
               "home page pubblica del sito (http://203.0.113.10/), la stessa gi&agrave; servita da "
               "Install_Apache/Configure_Apache nei lab precedenti: Meridian Outfitters &egrave; un rivenditore, "
               "quindi quella pagina &egrave; proprio il catalogo prodotti: la home elenca i prodotti in vendita e "
               "rimanda al catalogo completo in /prodotti/ &mdash; il refactor ha sostituito il vecchio connettore "
               "con uno nuovo, ma non ha toccato la pagina pubblica in s&eacute;, solo il codice che ci sta "
               "dietro.", "Bodyc"))
story.append(P("Sul lato attaccante non serve alcun tool nuovo: Burp Suite Community, gi&agrave; incluso in questa "
               "Kali, basta per tutto il lab &mdash; Proxy per vedere le risposte cos&igrave; come arrivano dal "
               "server (commenti HTML compresi), Repeater per rispedire manualmente una richiesta modificata.",
               "Bodyc"))
story.append(P("Stessa topologia dei lab precedenti del tier va, con Configure_Apache evidenziato in rosso su "
               "meridian-web01 &mdash; diagramma sorgente editabile in the-spare-copy-topology.drawio (in questa "
               "stessa cartella): copia di docs/labs/the-toolbox/the-toolbox-topology.drawio con il bordo rosso "
               "spostato su Configure_Apache e nessuna modifica al resto.", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(Spacer(1, 10))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: lo scenario &egrave; un controllo indipendente dopo la chiusura di un ticket di "
    "refactor sul connettore del catalogo prodotti &mdash; nessun riferimento ai lab precedenti, nessun "
    "collegamento alla loro trama. Solo l&#39;infrastruttura di rete &egrave; condivisa (sezione 2).",
    "<b>Pura identificazione, zero exploitation</b>: trovare ed esaminare un file esposto &egrave; analisi e "
    "reporting, non intrusione &mdash; nessun bypass di autenticazione, nessun accesso ottenuto, coerente col "
    "tier va.",
    "<b>Severit&agrave; proporzionata, non assoluta</b>: la flag finale non chiede &ldquo;&egrave; grave?&rdquo; ma "
    "&ldquo;quanto, rispetto a cosa&rdquo; &mdash; lo stesso giudizio comparativo gi&agrave; esercitato in &ldquo;Il "
    "linguaggio del rischio&rdquo; (quale dei due finding pesa di pi&ugrave;), qui applicato a un singolo finding e "
    "alla sua estensione pi&ugrave; grave possibile.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "Nessun componente nuovo: Configure_Apache, uno dei sette gi&agrave; documentati su meridian-web01, viene "
    "esteso &mdash; nessuna nuova VM, nessuna modifica di rete.",
    "OpenSSH e MySQL invariati; Apache pubblica in pi&ugrave; solo i due artefatti del rilascio (entry robots.txt "
    "+ file .bak), nient&#39;altro cambia.",
    "Nessun nuovo tool per l&#39;attaccante: Burp Suite Community, gi&agrave; incluso in questa Kali, basta "
    "&mdash; Proxy per leggere le risposte grezze, Repeater per rispedirle modificate &mdash; stessa disciplina "
    "gi&agrave; applicata in &ldquo;La cassetta degli attrezzi&rdquo; contro mitmproxy/cewl/gobuster.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda (flag)", "Risposta"]),
    body_row(["1",
              "Il robots.txt di meridian-web01 elenca pi&ugrave; di una entry Disallow. Quale di quelle directory "
              "esiste davvero sul server, ed &egrave; quindi stata lasciata esposta dall&#39;ultimo rilascio?",
              "FLAG{/legacy-build/}"]),
    body_row(["2",
              "Dentro quella directory trovi un singolo file, lasciato per errore da un vecchio sistema di build "
              "e servito come testo semplice invece di essere eseguito. Qual &egrave; il suo nome completo, "
              "estensione inclusa?",
              "FLAG{catalog-connector.php.bak}"]),
    body_row(["3",
              "Quel file &egrave; il vecchio codice PHP del connettore al database. Quale password in chiaro "
              "trovi hard-coded, associata all&#39;account catalog_ro?",
              "FLAG{Catal0g_RO_2024!}"]),
    body_row(["4",
              "Confrontando questo finding con una fuga di credenziali che avesse dato accesso in scrittura al "
              "database del catalogo, quale singola caratteristica dell&#39;account catalog_ro abbassa la "
              "severit&agrave; che assegni nel report?",
              "FLAG{READ-ONLY}"]),
]
story.append(make_table(flag_rows, [14 * mm, 108 * mm, 48 * mm]))
story.append(Spacer(1, 8))
story.append(P("Mappatura ECSF: Task T1 &ldquo;Identify, analyse and assess technical and organisational "
               "cybersecurity vulnerabilities&rdquo; + T8 &ldquo;Deploy penetration testing tools and test "
               "programs&rdquo; &middot; Skill S8 &ldquo;Use penetration testing tools effectively&rdquo; + S10 "
               "&ldquo;Decompose and analyse systems to identify weaknesses and ineffective controls&rdquo; "
               "&middot; Knowledge K8 &ldquo;Penetration testing tools&rdquo; + K10 &ldquo;Computer systems "
               "vulnerabilities&rdquo;.", "Bodyc"))
story.append(P("Perch&eacute; questi obiettivi", "H3c"))
story.extend(bullets([
    "<b>Flag 1 (robots.txt)</b>: riconoscere che un file pensato per i crawler dei motori di ricerca pu&ograve; "
    "rivelare l&#39;esistenza di percorsi che nessuno dovrebbe trovare &mdash; T1/K10, il primo riflesso di "
    "analisi di qualunque host pubblico.",
    "<b>Flag 2 (il nome del file)</b>: scomporre quello che si trova in quella directory invece di fermarsi alla "
    "sua semplice esistenza &mdash; S10.",
    "<b>Flag 3 (la password)</b>: stesso strumento (Burp Repeater) usato con l&#39;attenzione giusta a cosa "
    "restituisce davvero il server quando un&#39;estensione non viene interpretata &mdash; S8/K8.",
    "<b>Flag 4 (la severit&agrave;)</b>: lo stesso ragionamento comparativo gi&agrave; esercitato in &ldquo;Il "
    "linguaggio del rischio&rdquo;, qui applicato a un singolo finding e alla sua ipotetica versione peggiore "
    "&mdash; S10/K10.",
    "<b>Difficolt&agrave; &ldquo;Base&rdquo;</b>: un solo meccanismo da scoprire e un solo file da analizzare, "
    "pi&ugrave; breve di &ldquo;Il linguaggio del rischio&rdquo; perch&eacute; non richiede una ricerca CVE "
    "&mdash; il lavoro &egrave; quasi interamente sul singolo file trovato.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Componente", "OS / Tecnologia", "Install", "Configure"]),
    body_row(["meridian-web01", "Ubuntu Server 22.04 LTS", "- (nessun nuovo Install)",
              "Il sito vetrina di Meridian (home con i prodotti, catalogo /prodotti/ con una scheda per prodotto, "
              "pagina /contatti/ e foglio di stile /stile.css) resta quello gi&agrave; pubblicato da Configure_Apache, "
              "che viene esteso per aggiungere la entry Disallow: /legacy-build/ a robots.txt e pubblicare "
              "/legacy-build/catalog-connector.php.bak con la password hard-coded dell&#39;account catalog_ro "
              "citato nel sorgente (ruolo di sola lettura dichiarato nel codice, non un utente MySQL creato "
              "sull&#39;host)."]),
    body_row(["attacker", "Kali Linux 2026.x", "- (Burp Suite Community gi&agrave; in Kali)", "-"]),
]
story.append(make_table(tool_rows, [28 * mm, 32 * mm, 38 * mm, 72 * mm]))
story.append(Spacer(1, 8))
story.extend(bullets([
    "Nessun tool nuovo: Burp Suite Community &egrave; incluso di default in questa Kali &mdash; nessuna "
    "installazione, solo l&#39;uso del Proxy per leggere le risposte grezze (commenti HTML compresi, che un "
    "browser normale non mostra mai) e di Repeater per rispedire manualmente la richiesta al file .bak &mdash; "
    "coerente con la disciplina gi&agrave; vista in &ldquo;La cassetta degli attrezzi&rdquo; (nessun pacchetto "
    "nuovo quando quello gi&agrave; disponibile basta).",
    "Configure_Apache resta solo Configure: non installa nulla &mdash; scrive due file statici in pi&ugrave; (la "
    "riga in robots.txt e il backup) su un servizio gi&agrave; installato e configurato nei lab precedenti.",
    "Nessuna modifica agli altri servizi: Apache continua a servire solo HTTP sulla porta 80 (come gi&agrave; "
    "documentato in &ldquo;Come da manuale&rdquo;), OpenSSH e MySQL restano esattamente come configurati in "
    "&ldquo;Il linguaggio del rischio&rdquo;.",
]))

story.append(P("6. Playbook section", "H2c"))
story.append(P("Nessun componente nuovo, su un host gi&agrave; esistente: Configure_Apache, uno dei sette "
               "gi&agrave; documentati su meridian-web01, viene esteso. Nessun ruolo nuovo su attacker: Burp Suite "
               "Community resta quello gi&agrave; disponibile sulla Kali di base &mdash; nessuna CA da generare o "
               "fidare, perch&eacute; il traffico verso meridian-web01 &egrave; solo HTTP in chiaro sulla porta 80. "
               "Percorso dei playbook effettivi: catalogo/lab_CPPT/the-spare-copy/", "Bodyc"))
pb_rows = [
    head_row(["Componente", "Ruolo", "Tipo", "Cosa fa / installa"]),
    body_row(["meridian-web01", "Configure_Apache", "Configure",
              "Il sito vetrina di Meridian (home con i prodotti, catalogo /prodotti/, pagina /contatti/ e foglio di "
              "stile /stile.css) resta quello gi&agrave; pubblicato. Viene esteso per aggiungere la entry "
              "Disallow: /legacy-build/ a robots.txt e pubblicare /legacy-build/catalog-connector.php.bak (servito "
              "come testo semplice, non eseguito) con la password hard-coded dell&#39;account catalog_ro citato "
              "nel sorgente (ruolo di sola lettura dichiarato nel codice, non un utente MySQL realmente creato "
              "sull&#39;host); non installa pacchetti, non modifica OpenSSH o MySQL gi&agrave; configurati."]),
]
story.append(make_table(pb_rows, [26 * mm, 30 * mm, 20 * mm, 94 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Avviare Burp Suite e passarci il browser", "H3c"))
story.append(P("Burp Suite Community &egrave; gi&agrave; installato su questa Kali. Si avvia, si accetta il "
               "progetto temporaneo e si apre il browser integrato di Burp &mdash; gi&agrave; configurato per "
               "passare dal proxy interno su 127.0.0.1:8080; con un browser esterno basterebbe impostare lo stesso "
               "proxy nelle sue impostazioni di rete. A differenza del lab precedente (mitmproxy contro "
               "SharpenTool-target via HTTPS), qui non serve generare n&eacute; fidare alcun certificato: "
               "meridian-web01 serve solo HTTP sulla porta 80 (la 443 &egrave; chiusa, come gi&agrave; verificato in "
               "&ldquo;Come da manuale&rdquo;), quindi il traffico non &egrave; mai cifrato e Burp lo vede in chiaro "
               "senza dover intercettare nulla.", "Bodyc"))

story.append(P("2. Flag 1 &mdash; la entry in robots.txt", "H3c"))
story.append(P("Nel browser di Burp si visita http://203.0.113.10/robots.txt: &egrave; una normale richiesta GET "
               "/robots.txt HTTP/1.1 verso un percorso fisso e pubblico, lo stesso su qualunque sito &mdash; non "
               "serve nessun tool di scansione n&eacute; nessun indizio precedente, lo si chiede esattamente come "
               "si chiederebbe qualunque altra pagina. Il server risponde 200 OK con un corpo text/plain, che il "
               "browser mostra riga per riga cos&igrave; com&#39;&egrave;, senza nessun rendering HTML di mezzo "
               "&mdash; &egrave; testo puro, non una pagina. Mentre la richiesta passa dal proxy, Burp la registra "
               "automaticamente in Proxy &rarr; HTTP history; aprendo quella voce e guardando la tab Response si "
               "vede lo stesso contenuto, e tra le righe normali del file compare una entry che non dovrebbe "
               "esserci in un sito di produzione gi&agrave; rilasciato: Disallow: /legacy-build/. In questo primo "
               "passo Burp non &egrave; indispensabile per leggere il file &mdash; un browser qualsiasi lo "
               "mostrerebbe lo stesso &mdash; il suo valore qui &egrave; che la richiesta resta registrata e pronta "
               "da riusare nei passi successivi (Site map, poi Repeater per il file .bak), mantenendo tutto dentro "
               "lo stesso strumento per l&#39;intero lab. Il file serve a dire ai motori di ricerca cosa non "
               "indicizzare, ma non impedisce a nessuno di visitare quel percorso direttamente &mdash; anzi, lo "
               "indica a chiunque legga la risposta, Burp incluso.", "Bodyc"))
story.append(P("Il robots.txt elenca per&ograve; due entry, e solo una delle due &egrave; davvero il rilascio "
               "lasciato esposto: visitando entrambe, /cgi-bin/ risponde 404 Not Found (la directory non esiste "
               "proprio su questo host), mentre /legacy-build/ risponde 403 Forbidden (esiste, ha solo il listing "
               "disabilitato). La differenza tra &ldquo;non c&#39;&egrave;&rdquo; e &ldquo;c&#39;&egrave; ma non si "
               "pu&ograve; elencare&rdquo; &egrave; ci&ograve; che identifica l&#39;artefatto del rilascio: /cgi-bin/ "
               "&egrave; la riga standard presente su qualunque installazione Apache e non &egrave; la risposta "
               "&rarr; FLAG{/legacy-build/}.", "Bodyc"))

story.append(P("3. Flag 2 &mdash; il commento lasciato nel sorgente della home page", "H3c"))
story.append(P("Visitare direttamente http://203.0.113.10/legacy-build/ non restituisce un elenco dei file "
               "contenuti (directory listing disabilitato): Burp registra una risposta 403 Forbidden. Serve quindi "
               "sapere cosa cercare dentro quella directory, non limitarsi a guardarci dentro.", "Bodyc"))
story.append(P("Visitando anche la home page pubblica, http://203.0.113.10/ (il catalogo prodotti di Meridian, lo "
               "stesso sito gi&agrave; servito da Apache nei lab precedenti), Burp la aggiunge sia a HTTP history "
               "sia a Target &rarr; Site map, l&#39;albero che Burp costruisce da tutto ci&ograve; che si visita "
               "attraverso il proxy.", "Bodyc"))
story.append(P("Selezionando quella richiesta e aprendo la Response in modalit&agrave; Raw (il testo esatto "
               "arrivato dal server, non la pagina renderizzata) si vede ancora, in fondo al sorgente HTML, dopo "
               "l&#39;elenco dei prodotti, un commento lasciato per errore dal refactor del connettore del catalogo "
               "&mdash; invisibile nel browser normale, perch&eacute; i commenti HTML non vengono mai mostrati a "
               "schermo, ma presente nella risposta grezza che Burp mostra cos&igrave; com&#39;&egrave;:", "Bodyc"))
story.append(code_block(["&lt;!-- TODO: rimuovere catalog-connector.php dopo il refactor --&gt;"]))
story.append(P("Il commento rivela il nome del vecchio file sorgente, catalog-connector.php. Combinando questo "
               "nome con la directory trovata alla Flag 1 e la convenzione pi&ugrave; comune per i backup lasciati "
               "da un sistema di build (estensione .bak aggiunta al nome originale) si ottiene il percorso "
               "completo da verificare al passo successivo &rarr; FLAG{catalog-connector.php.bak}.", "Bodyc"))

story.append(P("4. Flag 3 &mdash; Repeater e la password hard-coded", "H3c"))
story.append(P("Nella Site map o nella HTTP history si fa clic destro sulla richiesta alla home page e si sceglie "
               "&ldquo;Send to Repeater&rdquo; (o Ctrl+R): si apre una scheda in Repeater con la stessa richiesta, "
               "pronta per essere modificata e rispedita manualmente, senza dover passare di nuovo dal browser. Si "
               "cambia la prima riga della richiesta da:", "Bodyc"))
story.append(code_block(["GET / HTTP/1.1"]))
story.append(P("a:", "Bodyc"))
story.append(code_block(["GET /legacy-build/catalog-connector.php.bak HTTP/1.1"]))
story.append(P("e si clicca Send. La Response che torna (200 OK) non &egrave; HTML: &egrave; il codice PHP del "
               "vecchio connettore al database, stampato in chiaro, perch&eacute; l&#39;estensione .bak non "
               "&egrave; mappata da Apache a nessun interprete (non &egrave; .php) &mdash; il server non esegue il "
               "file, lo serve cos&igrave; com&#39;&egrave;, esattamente il motivo per cui un file di backup "
               "lasciato nella webroot &egrave; pericoloso. Dentro compaiono le credenziali hard-coded del vecchio "
               "connettore:", "Bodyc"))
story.append(code_block([
    "$db_host = 'localhost';",
    "$db_user = 'catalog_ro';",
    "$db_pass = 'Catal0g_RO_2024!';",
]))
story.append(P("La password in chiaro &egrave; proprio quella: nessun hash da craccare, nessun bypass &mdash; "
               "&egrave; scritta cos&igrave; nel sorgente &rarr; FLAG{Catal0g_RO_2024!}.", "Bodyc"))

story.append(P("5. Flag 4 &mdash; valutare la severit&agrave; del finding", "H3c"))
story.append(P("Le credenziali trovate non vanno usate e non sono utilizzabili: sul bersaglio non esiste alcun "
               "utente MySQL catalog_ro n&eacute; il database del catalogo. Il lab si ferma "
               "all&#39;identificazione del file esposto, e la flag 4 &egrave; un giudizio di severit&agrave; sul "
               "ruolo dichiarato dall&#39;account nel sorgente, non un accesso da provare.", "Bodyc"))
story.append(P("Il ruolo dichiarato per catalog_ro nel codice &egrave; di sola lettura, come dice il nome stesso "
               "dell&#39;account: chi ottenesse quelle credenziali potrebbe leggere i dati, non modificarli "
               "n&eacute; cancellarli. Confrontando "
               "questo scenario con un&#39;ipotetica fuga di credenziali che avesse invece dato accesso in "
               "scrittura allo stesso database, l&#39;impatto sulla Integrity e sulla Availability dei dati sarebbe "
               "stato molto pi&ugrave; grave di quello osservato qui, dove resta confinato alla sola "
               "Confidentiality. Questa singola caratteristica &mdash; l&#39;accesso di sola lettura &mdash; "
               "&egrave; ci&ograve; che giustifica una severit&agrave; pi&ugrave; bassa nel report rispetto a "
               "quella versione peggiore &rarr; FLAG{READ-ONLY}.", "Bodyc"))

story.append(P("6. Riepilogo del finding", "H3c"))
story.append(P("Un singolo artefatto dimenticato da un rilascio &mdash; un file di backup non ripulito &mdash; ha "
               "esposto pubblicamente le credenziali di un account del database. La severit&agrave; resta "
               "contenuta solo perch&eacute; quell&#39;account non ha permessi di scrittura: lo stesso errore, con "
               "un account diverso, sarebbe stato molto peggio. Il finding va comunque riportato e corretto prima "
               "del prossimo rilascio.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
