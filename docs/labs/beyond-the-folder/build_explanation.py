# -*- coding: utf-8 -*-
# Genera docs/labs/beyond-the-folder/beyond-the-folder_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py beyond-the-folder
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

LAB_DIR = lab_dir("beyond-the-folder")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("beyond-the-folder", "beyond-the-folder-topology")
OUT_PDF = os.path.join(LAB_DIR, "beyond-the-folder_explanation.pdf")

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

story.append(P("Oltre la cartella &mdash; Explanation", "H1c"))
story.append(P("Ruolo: Penetration Tester &mdash; tier va (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("Lab id: beyond-the-folder &middot; Difficolt&agrave;: Intermedio &middot; Durata stimata: ~1.5h-2h", "Meta"))
story.append(P("Lab component: lxr:net-perimeter (condiviso con &ldquo;Primo contatto&rdquo;, &ldquo;Come da "
               "manuale&rdquo;, &ldquo;Il linguaggio del rischio&rdquo;, &ldquo;La cassetta degli attrezzi&rdquo; e "
               "&ldquo;La copia di troppo&rdquo;)", "Meta"))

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
               "componente nuovo: Configure_Apache, gi&agrave; su meridian-web01, viene esteso per pubblicare un "
               "endpoint per il download delle foto prodotto in alta risoluzione &mdash; il primo codice eseguito "
               "lato server mai aggiunto su questa macchina: finora Apache ha sempre servito solo contenuto statico. "
               "L&#39;endpoint &egrave; un piccolo script CGI Python, abilitato con a2enmod cgi (con l&#39;MPM event "
               "di Ubuntu il modulo attivato &egrave; mod_cgid): Python 3 &egrave; gi&agrave; presente di default su "
               "Ubuntu Server 22.04, quindi non serve installare nessun nuovo pacchetto. Il &ldquo;connettore di "
               "download&rdquo; citato nel brief &egrave; esattamente questo script, raggiungibile su "
               "http://203.0.113.10/cgi-bin/catalog-photo-export.py &mdash; OpenSSH e MySQL restano com&#39;erano; "
               "su Apache si attiva CGI.", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(Spacer(1, 10))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: lo scenario &egrave; una verifica indipendente prima del lancio di una nuova "
    "funzione di download foto &mdash; nessun riferimento ai lab precedenti, nessun collegamento alla loro trama. "
    "Solo l&#39;infrastruttura di rete &egrave; condivisa (sezione 2).",
    "<b>Difficolt&agrave; pi&ugrave; alta per scelta deliberata</b>: a differenza di &ldquo;La copia di "
    "troppo&rdquo;, qui il primo tentativo ovvio (../../../etc/passwd in chiaro) viene bloccato &mdash; bisogna "
    "capire che l&#39;input passa per due fasi di decodifica distinte e costruire un payload che sopravviva alla "
    "prima e si attivi solo dopo la seconda.",
    "<b>Pura identificazione, zero exploitation</b>: leggere un file non previsto &egrave; analisi e reporting, non "
    "intrusione &mdash; nessun accesso interattivo ottenuto, coerente col tier va.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "Nessun componente nuovo: Configure_Apache, uno dei sette gi&agrave; su meridian-web01, viene esteso; nessuna "
    "nuova VM, nessuna modifica di rete.",
    "Impronta minima: Python 3 &egrave; gi&agrave; sul sistema di default &mdash; basta abilitare CGI (mod_cgid), "
    "nessun nuovo Install_* (coerente con lo stile gi&agrave; visto in &ldquo;La cassetta degli attrezzi&rdquo; e "
    "&ldquo;La copia di troppo&rdquo;: nessun tool nuovo quando quello gi&agrave; disponibile basta).",
    "OpenSSH e MySQL invariati; Apache resta solo sulla porta 80, con CGI attivo.",
]))
story.append(P("Sul tool", "H3c"))
story.extend(bullets([
    "Nessun nuovo tool per l&#39;attaccante, ma un uso pi&ugrave; ampio di quello esistente: Burp Suite Community, "
    "gi&agrave; incluso in questa Kali, basta &mdash; ma stavolta non bastano solo Proxy e Repeater: serve anche "
    "Decoder, per costruire a mano il payload a doppia codifica URL.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda", "Risposta"]),
    body_row(["1",
              "Scrivi il valore esatto del parametro filename con cui sei riuscito a farti consegnare un file "
              "fuori dalla cartella delle foto.",
              "FLAG{..%252f..%252f..%252fetc/passwd}"]),
    body_row(["2",
              "Nel contenuto di /etc/passwd che ottieni, quale account di sistema ha una shell interattiva "
              "(/bin/bash) quando invece dovrebbe averne una non interattiva, rendendo pi&ugrave; pericoloso un "
              "eventuale accesso futuro a quell&#39;account?",
              "FLAG{www-data}"]),
    body_row(["3",
              "Confrontando questo finding con una variante dello stesso endpoint che avesse permesso anche la "
              "scrittura di file arbitrari sul server, oltre alla Confidentiality gi&agrave; persa qui, quale altra "
              "propriet&agrave; della CIA triad verrebbe coinvolta?",
              "FLAG{INTEGRITY}"]),
]
story.append(make_table(flag_rows, [14 * mm, 108 * mm, 48 * mm]))
story.append(P("<i>Flag 1: &egrave; accettata qualunque risposta che soddisfi la regola di verifica descritta "
               "nella lab solution; la forma qui sopra &egrave; un esempio corretto.</i>", "Bodyc"))
story.append(Spacer(1, 8))
story.append(P("Perch&eacute; questi obiettivi", "H3c"))
story.extend(bullets([
    "<b>Flag 1 (il payload a doppia decodifica)</b>: capire che un filtro applicato prima di una trasformazione (qui "
    "un decode) pu&ograve; essere aggirato sfruttando la trasformazione stessa &mdash; T1/T8/S8, il cuore tecnico di "
    "questo lab.",
    "<b>Flag 2 (l&#39;account con la shell sbagliata)</b>: decomporre il contenuto di un file di sistema per trovare "
    "un dettaglio di hardening mancante, non limitarsi ad aprirlo e basta &mdash; S9/K4, finora praticata una sola "
    "volta nel tier va.",
    "<b>Flag 3 (la severit&agrave;)</b>: lo stesso ragionamento comparativo gi&agrave; esercitato in &ldquo;Il "
    "linguaggio del rischio&rdquo; e &ldquo;La copia di troppo&rdquo;, applicato qui al confronto tra sola lettura e "
    "lettura+scrittura.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Host", "OS", "Install", "Configure"]),
    body_row(["meridian-web01", "Ubuntu Server 22.04 LTS", "- (Python 3 gi&agrave; presente di default)",
              "Configure_Apache (esteso: attiva CGI e pubblica lo script che serve le foto prodotto; il parametro "
              "filename blocca &#39;../&#39; in chiaro ma poi lo decodifica una seconda volta; www-data con shell "
              "/bin/bash)"]),
    body_row(["attacker", "Kali Linux 2026.x", "- (Burp Suite Community gi&agrave; in Kali)", "-"]),
]
story.append(make_table(tool_rows, [28 * mm, 32 * mm, 38 * mm, 72 * mm]))
story.append(Spacer(1, 8))
story.extend(bullets([
    "Stesso principio gi&agrave; visto nelle altre Install_*: quando il pacchetto serve davvero ma &egrave; gi&agrave; "
    "sul sistema, non c&#39;&egrave; nessun nuovo Install_* da aggiungere.",
    "Configure_Apache resta solo Configure: attiva un modulo gi&agrave; presente, pubblica file e cambia la shell "
    "di www-data, non installa pacchetti.",
    "Nessuna modifica ai servizi esistenti: Apache continua a servire solo HTTP sulla porta 80, OpenSSH e MySQL "
    "restano esattamente come configurati nei lab precedenti.",
]))

story.append(P("6. Playbook section", "H2c"))
pb_rows = [
    head_row(["Host", "Ruolo", "Tipo", "Descrizione"]),
    body_row(["meridian-web01", "Configure_Apache", "Configure",
              "Abilita mod_cgi su Apache e pubblica lo script che serve le foto prodotto tramite il parametro "
              "filename; il filtro blocca &#39;../&#39; in chiaro ma poi decodifica di nuovo l&#39;input prima di "
              "usarlo, permettendo di risalire fino a /etc/passwd con un payload a doppia codifica URL, e imposta "
              "/bin/bash come shell dell&#39;utente www-data con cui gira Apache."]),
]
story.append(make_table(pb_rows, [26 * mm, 30 * mm, 20 * mm, 94 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Ricognizione iniziale", "H3c"))
story.append(P("Prima di toccare Burp, una ricognizione rapida sull&#39;host stabilisce cosa c&#39;&egrave; "
               "davvero in ascolto e dove si trova l&#39;endpoint di download &mdash; nessun dato tecnico &egrave; "
               "gi&agrave; pronto da leggere nel testo, ogni elemento qui sotto viene da un comando eseguito "
               "davvero:", "Bodyc"))
story.append(code_block([
    "$ nmap -sV 203.0.113.10",
    "22/tcp   open   ssh     OpenSSH 7.2p2 Ubuntu 4ubuntu2.10 (Ubuntu Linux)",
    "80/tcp   open   http    Apache httpd 2.4.18 ((Ubuntu))",
    "443/tcp  closed https",
    "3306/tcp open   mysql   MySQL 5.7.17",
]))
story.append(P("Il file robots.txt conferma che sul server gira del codice, ma non indica l&#39;endpoint preciso:", "Bodyc"))
story.append(code_block([
    "$ curl http://203.0.113.10/robots.txt",
    "User-agent: *",
    "Disallow: /cgi-bin/",
    "Disallow: /legacy-build/",
]))
story.append(P("(il percorso /cgi-bin/ conferma che il server esegue codice, ma l&#39;endpoint non va cercato alla "
               "cieca: &egrave; linkato in chiaro in fondo a ogni scheda prodotto. La home contiene ancora il "
               "commento HTML &lt;!-- TODO: rimuovere catalog-connector.php dopo il refactor --&gt;, eredit&agrave; "
               "dei lab precedenti: qui non serve alla soluzione, va solo annotato). La scheda di un prodotto "
               "qualsiasi contiene il link effettivo:", "Bodyc"))
story.append(code_block([
    "&lt;p&gt;&lt;a href=\"/cgi-bin/catalog-photo-export.py?filename=tenda-dolomia-2p-hires.png\"&gt;",
    "&nbsp;&nbsp;Scarica in alta risoluzione&lt;/a&gt;&lt;/p&gt;",
]))
story.append(P("Il download legittimo risponde:", "Bodyc"))
story.append(code_block([
    "HTTP/1.1 200 OK",
    "Server: Apache/2.4.18 (Ubuntu)",
    "Content-Disposition: attachment; filename=\"tenda-dolomia-2p-hires.png\"",
    "Transfer-Encoding: chunked",
    "Content-Type: image/png",
]))
story.append(P("2. Avviare Burp Suite e passarci il browser", "H3c"))
story.append(P("Burp Suite Community &egrave; gi&agrave; installato su questa Kali. Si avvia, si accetta il "
               "progetto temporaneo e si apre il browser integrato di Burp &mdash; gi&agrave; configurato per "
               "passare dal proxy interno su 127.0.0.1:8080. Come nel lab precedente, meridian-web01 serve solo "
               "HTTP sulla porta 80 (la 443 &egrave; chiusa), quindi non serve generare n&eacute; fidare alcun "
               "certificato: il traffico non &egrave; mai cifrato e Burp lo vede in chiaro senza dover intercettare "
               "nulla.", "Bodyc"))

story.append(P("3. Flag 1 &mdash; il payload a doppia decodifica", "H3c"))
story.append(P("Nel browser di Burp si apre la scheda di un prodotto, es. "
               "http://203.0.113.10/prodotti/tenda-dolomia-2p/, e si clicca su &ldquo;Scarica in alta "
               "risoluzione&rdquo;: la richiesta risultante, visibile in Proxy &rarr; HTTP history, &egrave; "
               "qualcosa come:", "Bodyc"))
story.append(code_block(["GET /cgi-bin/catalog-photo-export.py?filename=tenda-dolomia-2p-hires.png HTTP/1.1"]))
story.append(P("Le immagini sono salvate in /var/www/images/, tre livelli sotto la radice del filesystem. Si manda "
               "la richiesta a Repeater (Ctrl+R) e si prova il tentativo pi&ugrave; ovvio, cambiando il parametro "
               "in:", "Bodyc"))
story.append(code_block(["filename=../../../etc/passwd"]))
story.append(P("La risposta &egrave; 403 Forbidden con corpo &ldquo;Nome file non valido&rdquo; (un messaggio dello "
               "script, non di Apache): il filtro dell&#39;applicazione cerca la sequenza letterale ../ nel valore "
               "ricevuto e, trovandola, blocca la richiesta. Bisogna quindi evitare che quella sequenza sia "
               "visibile al filtro nel momento in cui lo controlla.", "Bodyc"))
story.append(P("Si apre Burp Decoder e si incolla ../../../etc/passwd. Il pulsante &ldquo;Encode as URL&rdquo; di "
               "Decoder codifica ogni carattere riservato della stringa, non solo le barre di traversal: "
               "applicarlo due volte di seguito all&#39;intera stringa produce "
               "%252e%252e%252f%252e%252e%252f%252e%252e%252fetc%252fpasswd &mdash; una forma pi&ugrave; lunga di "
               "quella della flag, in cui anche i punti sono codificati e non solo le barre, ma che il server "
               "accetta allo stesso modo, perch&eacute; dopo le due decodifiche porta comunque allo stesso percorso "
               "finale. La forma mostrata dalla flag &egrave; pi&ugrave; corta "
               "perch&eacute; codifica a mano, due volte, solo le tre barre di traversal (/ &rarr; %2f al primo "
               "passaggio, %2f &rarr; %252f al secondo), lasciando il resto &mdash; compresa la barra tra etc e "
               "passwd &mdash; in chiaro. Si prova prima la singola codifica (..%2f..%2f..%2fetc/passwd) a Repeater "
               "e viene bloccato di nuovo, perch&eacute; lo script legge i parametri nel modo standard, che li "
               "decodifica una prima volta, e solo dopo il filtro li controlla (Apache passa la query string allo "
               "script cos&igrave; com&#39;&egrave;) &mdash; quindi il filtro vede comunque ../ in chiaro. Si "
               "codifica allora una seconda volta solo le tre barre di traversal, ottenendo:", "Bodyc"))
story.append(code_block(["..%252f..%252f..%252fetc/passwd"]))
story.append(P("Questa volta il filtro, al momento del controllo, vede la stringa ..%252f &mdash; non contiene "
               "../ in chiaro, quindi passa. Ma lo script, prima di usare il valore per aprire il file, esegue una "
               "sua decodifica URL aggiuntiva (pensata per gestire normalmente nomi file con spazi o caratteri "
               "speciali): a quel punto %25 diventa %, e ..%252f diventa ../ &mdash; ma ormai il controllo &egrave; "
               "gi&agrave; stato superato. Si invia con Repeater e la Response arriva 200 OK:", "Bodyc"))
story.append(code_block([
    "HTTP/1.1 200 OK",
    "Content-Disposition: attachment; filename=\"passwd\"",
    "Content-Type: application/octet-stream",
]))
story.append(P("seguita da /etc/passwd in chiaro (24 righe):", "Bodyc"))
story.append(code_block([
    "root:x:0:0:root:/root:/bin/bash",
    "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin",
    "www-data:x:33:33:www-data:/var/www:/bin/bash",
    "...",
]))
story.append(P("Il cambio di Content-Type rispetto al download legittimo (image/png) e il nome del file "
               "nell&#39;header sono la prova che il server ha consegnato un file fuori dalla cartella delle foto "
               "&mdash; la richiesta che funziona &rarr; FLAG{..%252f..%252f..%252fetc/passwd}.", "Bodyc"))
story.append(P("Verifica della risposta", "H3c"))
story.append(P("&Egrave; corretta qualunque risposta che soddisfi entrambe le condizioni, nell&#39;ordine in cui le "
               "applica la macchina:", "Bodyc"))
story.extend(bullets([
    "dopo UNA decodifica percent il valore non contiene ancora la sequenza ../, altrimenti il controllo dello "
    "script l&#39;avrebbe rifiutata con 403 &ldquo;Nome file non valido&rdquo;;",
    "dopo DUE decodifiche &egrave; un percorso che esce dalla cartella delle foto e arriva a /etc/passwd.",
]))
story.append(P("Passano quindi tutte le forme misurate qui sopra; non conta quali caratteri siano stati "
               "codificati, purch&eacute; le tre risalite sopravvivano alla prima decodifica.", "Bodyc"))

story.append(P("4. Flag 2 &mdash; l&#39;account con la shell sbagliata", "H3c"))
story.append(P("Scorrendo le righe di /etc/passwd nella Response di Repeater, tutti gli account di servizio "
               "terminano con /usr/sbin/nologin &mdash; l&#39;unica eccezione innocua &egrave; sync, che ha "
               "/bin/sync, un comando e non una shell. Una voce per&ograve; spicca:", "Bodyc"))
story.append(code_block(["www-data:x:33:33:www-data:/var/www:/bin/bash"]))
story.append(P("Su Ubuntu questo account ha di default /usr/sbin/nologin: qui la shell &egrave; stata cambiata "
               "nella configurazione di Apache. L&#39;account con cui gira Apache ha quindi una shell interattiva "
               "vera (/bin/bash) invece della non-interattiva che ci si aspetterebbe da un account di servizio "
               "&mdash; un dettaglio di hardening mancante: se quell&#39;account venisse mai compromesso (ad "
               "esempio tramite una vulnerabilit&agrave; nello stesso endpoint di questo lab, portata un passo "
               "oltre la sola lettura), l&#39;attaccante avrebbe subito una shell utilizzabile, non un vicolo "
               "cieco. Root e l&#39;utente umano della macchina hanno anch&#39;essi /bin/bash, ed &egrave; normale: "
               "la domanda riguarda gli account di sistema, e tra questi solo www-data ha una shell interattiva "
               "&rarr; FLAG{www-data}.", "Bodyc"))

story.append(P("5. Flag 3 &mdash; valutare la severit&agrave;", "H3c"))
story.append(P("L&#39;impatto osservato qui &egrave; di sola lettura: si perde Confidentiality (si legge un file "
               "non previsto), ma Integrity e Availability restano intatte &mdash; nessun dato &egrave; stato "
               "modificato o cancellato. La stessa pagina di PortSwigger sulla path traversal segnala che, in "
               "alcuni casi, un bug di questo tipo permette anche la scrittura di file arbitrari sul server, fino a "
               "comprometterlo del tutto. Confrontando questo finding con quella variante peggiore, "
               "l&#39;attaccante potrebbe sovrascrivere pagine, configurazioni o codice eseguito dal server: oltre "
               "alla Confidentiality gi&agrave; persa qui, verrebbe coinvolta anche l&#39;Integrity &mdash; un "
               "salto di severit&agrave; netto rispetto al solo finding osservato in questo lab &rarr; "
               "FLAG{INTEGRITY}.", "Bodyc"))

story.append(P("6. Riepilogo del finding", "H3c"))
story.append(P("Un controllo di sicurezza c&#39;era, ma applicato nel momento sbagliato: prima di una "
               "trasformazione (il decode) che poteva ancora cambiare il valore gi&agrave; controllato. Il "
               "risultato &egrave; una lettura arbitraria di file sul server, qui limitata alla sola "
               "confidenzialit&agrave; perch&eacute; il bug non permette la scrittura &mdash; ma la stessa svista, "
               "su un endpoint che permettesse anche di scrivere, avrebbe un impatto molto pi&ugrave; serio. Il "
               "finding va comunque corretto spostando il controllo dopo la decodifica, o eliminando del tutto la "
               "necessit&agrave; di decodificare lato applicativo.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
