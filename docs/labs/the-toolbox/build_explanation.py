# -*- coding: utf-8 -*-
# Genera docs/labs/the-toolbox/the-toolbox_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py the-toolbox
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                 Image, HRFlowable)

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from labdoc import lab_dir, diagram  # noqa: E402

LAB_DIR = lab_dir("the-toolbox")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("the-toolbox", "the-toolbox-topology")
OUT_PDF = os.path.join(LAB_DIR, "the-toolbox_explanation.pdf")

INK = colors.HexColor("#111111")
ACCENT = colors.HexColor("#1564bf")
SUBACCENT = colors.HexColor("#2a3a67")
LINE = colors.HexColor("#d8dde6")
PANEL = colors.HexColor("#f2f4f8")
TABLE_HEAD = colors.HexColor("#16213d")

styles = {
    "H1c": ParagraphStyle("H1c", fontName="Helvetica-Bold", fontSize=22, leading=26,
                           textColor=INK, spaceAfter=6),
    "Meta": ParagraphStyle("Meta", fontName="Helvetica", fontSize=10.5, leading=14,
                            textColor=INK, spaceAfter=2),
    "H2c": ParagraphStyle("H2c", fontName="Helvetica-Bold", fontSize=15, leading=19,
                           textColor=ACCENT, spaceBefore=14, spaceAfter=6),
    "H3c": ParagraphStyle("H3c", fontName="Helvetica-Bold", fontSize=12, leading=15,
                           textColor=INK, spaceBefore=10, spaceAfter=4),
    "H3i": ParagraphStyle("H3i", fontName="Helvetica-BoldOblique", fontSize=12.5, leading=15,
                           textColor=SUBACCENT, spaceBefore=10, spaceAfter=4),
    "Bodyc": ParagraphStyle("Bodyc", fontName="Helvetica", fontSize=10.5, leading=15,
                             textColor=INK, spaceAfter=7, alignment=TA_JUSTIFY),
    "Bullet": ParagraphStyle("Bullet", fontName="Helvetica", fontSize=10.5, leading=15,
                              textColor=INK, leftIndent=14, bulletIndent=0, spaceAfter=6,
                              alignment=TA_JUSTIFY),
    "Caption": ParagraphStyle("Caption", fontName="Helvetica", fontSize=10, leading=13.5,
                               textColor=INK, spaceBefore=4, spaceAfter=10),
    "CellHead": ParagraphStyle("CellHead", fontName="Helvetica-Bold", fontSize=10, leading=13,
                                textColor=colors.white),
    "Cell": ParagraphStyle("Cell", fontName="Helvetica", fontSize=10, leading=13.5, textColor=INK),
    "CellMono": ParagraphStyle("CellMono", fontName="Courier", fontSize=9, leading=12.5, textColor=INK),
    "CodeBlock": ParagraphStyle("CodeBlock", fontName="Courier", fontSize=9.5, leading=13,
                                 textColor=INK),
}


def P(text, style="Bodyc"):
    return Paragraph(text, styles[style])


def bullets(items):
    out = []
    for it in items:
        out.append(Paragraph("&#8226;&nbsp;&nbsp;" + it, styles["Bullet"]))
    return out


def code_block(lines):
    text = "<br/>".join(l.replace(" ", "&nbsp;") if l else "&nbsp;" for l in lines)
    para = Paragraph(text, styles["CodeBlock"])
    t = Table([[para]], colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return [Spacer(1, 4), t, Spacer(1, 8)]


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
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEAD),
        ("GRID", (0, 0), (-1, -1), 0.6, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PANEL]),
    ]))
    return t


story = []

story.append(P("La cassetta degli attrezzi &mdash; Explanation", "H1c"))
story.append(P("<b>Ruolo</b>: Penetration Tester &mdash; tier <b>va</b> (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("<b>Lab id</b>: the-toolbox &middot; <b>Difficolt&agrave;</b>: Intermedio &middot; "
               "<b>Durata stimata</b>: ~1.5h-2h", "Meta"))
story.append(P("<b>Lab component</b>: lxr:net-perimeter (condiviso con &ldquo;Primo contatto&rdquo;, &ldquo;Come da "
               "manuale&rdquo; e &ldquo;Il linguaggio del rischio&rdquo;)", "Meta"))
story.append(Spacer(1, 6))
story.append(HRFlowable(width="100%", thickness=0.75, color=LINE, spaceAfter=10))

story.append(P("1. Schermata del lab (Avvia lab)", "H2c"))
story.append(P("Screenshot reale della pagina di briefing cos&igrave; come appare oggi in piattaforma (versione "
               "HTB-restyled). La pagina &egrave; un mock-up concettuale: non c&#39;&egrave; un ambiente live dietro. "
               "Come per i lab precedenti, nessun dato tecnico &egrave; gi&agrave; pronto da leggere nel testo: ogni "
               "finding deve emergere da un comando eseguito davvero (vedi sezione 7).", "Bodyc"))
story.append(fitted_image(SCREENSHOT, 160 * mm, 95 * mm))
story.append(Spacer(1, 10))

story.append(P("2. Infrastruttura", "H2c"))
story.append(P("Questo lab riusa l&#39;ambiente di &ldquo;Il linguaggio del rischio&rdquo;, l&#39;ultimo lab della "
               "catena (stesso lxr:net-perimeter): stessa rete e stesso scope dichiarato verso Meridian di &ldquo;"
               "Primo contatto&rdquo; (203.0.113.0/28), ma gli host sono quelli gi&agrave; aggiornati fino a quel "
               "punto &mdash; su meridian-web01 sono gi&agrave; presenti Install_MySQL_Server e "
               "Configure_MySQL_Server, assenti invece in &ldquo;Primo contatto&rdquo;. Nulla cambia su "
               "meridian-web01, meridian-dev01 o sul router &mdash; questo lab non tocca Meridian. Su "
               "meridian-web01, Configure_Apache continua a pubblicare il sito vetrina di Meridian (home con i "
               "prodotti, catalogo /prodotti/ con una scheda per prodotto, pagina /contatti/ e foglio di stile "
               "/stile.css), esattamente come nei lab precedenti. L&#39;unica aggiunta &egrave; una VM nuova sulla "
               "LAN dell&#39;attaccante (198.51.100.0/24, la stessa dell&#39;host attacker, non il segmento del "
               "cliente): SharpenTool-target, un bersaglio di calibrazione tutto tuo, con una risposta nota in "
               "anticipo, usato solo per verificare che il toolkit funzioni prima di puntarlo su un cliente vero. "
               "mitmproxy, cewl e gobuster sono gi&agrave; inclusi in questa Kali: nessun pacchetto viene installato "
               "su attacker per questo lab.", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(P("Stessa topologia di &ldquo;Il linguaggio del rischio&rdquo; (che a sua volta eredita rete e scope "
               "da &ldquo;Primo contatto&rdquo;), con l&#39;aggiunta di SharpenTool-target sulla LAN "
               "dell&#39;attaccante &mdash; diagramma sorgente editabile in the-toolbox-topology.drawio (in questa "
               "stessa cartella): una copia di docs/labs/risk-language/risk-language-topology.drawio con la nuova "
               "VM evidenziata in rosso (componenti riusati: Install_Apache e Configure_Apache) e nessuna modifica "
               "al resto &mdash; meridian-web01 mantiene la configurazione gi&agrave; documentata nei lab "
               "precedenti.", "Caption"))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: la narrativa non fa alcun riferimento ai lab precedenti &mdash; nessun "
    "collegamento alla trama di Meridian. Solo l&#39;infrastruttura di rete &egrave; condivisa (sezione 2); questo "
    "lab non tocca nemmeno Meridian, lavora esclusivamente sulla LAN dell&#39;attaccante.",
    "<b>Calibrazione, non scoperta</b>: a differenza di tutti i lab precedenti, qui lo studente conosce gi&agrave; "
    "la risposta attesa di ogni strumento &mdash; l&#39;obiettivo non &egrave; trovare qualcosa di nuovo, ma "
    "dimostrare che il proprio toolkit restituisce davvero quella risposta, prima di un ingaggio vero.",
    "<b>Nessun tool reinstallato inutilmente</b>: mitmproxy, cewl e gobuster sono gi&agrave; nella Kali di questo "
    "range (verificato su kali.org/tools/kali-meta/) &mdash; coerente con la stessa disciplina gi&agrave; applicata "
    "in Primo contatto e Come da manuale contro gli Install fittizi.",
    "<b>Nessuna exploitation</b>: generare un certificato, farlo fidare, instradare traffico, costruire una "
    "wordlist &mdash; tutte attivit&agrave; di setup/enumerazione, coerenti col tier va.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "<b>Un&#39;unica VM nuova, sulla LAN dell&#39;attaccante</b>: non &egrave; un asset del cliente, non ha scope "
    "da verificare &mdash; deliberatamente separata da Meridian, per restare coerente con l&#39;idea di &ldquo;"
    "bersaglio di calibrazione proprio, non del cliente&rdquo;.",
    "<b>Risposte fissate in anticipo</b>: la versione di Apache, l&#39;header di risposta e il path nascosto su "
    "SharpenTool-target sono valori noti e fissi &mdash; lo studente li confronta con l&#39;output reale dei suoi "
    "strumenti, non li scopre da zero.",
    "<b>Nessuna modifica a Meridian</b>: meridian-web01, meridian-dev01 e il router restano esattamente come "
    "documentato nei lab precedenti.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda", "Risposta"]),
    [Paragraph("1", styles["Cell"]),
     Paragraph("Dopo aver generato il certificato CA di mitmproxy, averlo reso fidato sul sistema e instradato il "
               "traffico verso SharpenTool-target attraverso il proxy, quale valore compare nell&#39;header di "
               "risposta una volta decifrato il traffico HTTPS?", styles["Cell"]),
     Paragraph("FLAG{TOOLKIT-VERIFIED}", styles["CellMono"])],
    [Paragraph("2", styles["Cell"]),
     Paragraph("Generando con cewl una wordlist su misura dal contenuto del sito di SharpenTool-target e usandola "
               "con gobuster per la content discovery, quale endpoint nascosto - mai linkato da nessuna pagina, "
               "introvabile con una wordlist generica - riesci a scoprire?", styles["Cell"]),
     Paragraph("FLAG{ZEPHYRION}", styles["CellMono"])],
]
story.append(make_table(flag_rows, [14 * mm, 108 * mm, 48 * mm]))
story.append(Spacer(1, 8))
story.append(P("Mappatura ECSF: Task T8 &ldquo;Deploy penetration testing tools and test programs&rdquo; &middot; "
               "Skill S8 &ldquo;Use penetration testing tools effectively&rdquo; &middot; Knowledge K8 &ldquo;"
               "Penetration testing tools&rdquo;.", "Bodyc"))
story.append(P("Perch&eacute; questi obiettivi", "H3i"))
story.extend(bullets([
    "<b>Flag 1 (mitmproxy)</b>: l&#39;unico passaggio di setup davvero nuovo in tutto il percorso va &mdash; "
    "generare una CA, farla fidare dal sistema, instradarci il traffico &mdash; il punto dove la maggior parte dei "
    "principianti si blocca durante un ingaggio vero su un&#39;applicazione web.",
    "<b>Flag 2 (cewl + gobuster)</b>: tecnica mai usata nei lab precedenti (wordlist costruita sul contenuto del "
    "target, non presa da una lista generica gi&agrave; pronta come in Come da manuale) &mdash; dimostra che una "
    "wordlist su misura trova cose che una generica non troverebbe mai.",
    "<b>Nessuna flag richiede exploitation</b>: sono entrambe verifiche di corretto funzionamento del toolkit, non "
    "ricerca di vulnerabilit&agrave;.",
    "<b>Difficolt&agrave; &ldquo;Intermedio&rdquo;</b>: ultimo lab del tier va prima del passaggio al tier pt, "
    "leggermente pi&ugrave; impegnativo dei precedenti nonostante le sole due flag, per via dell&#39;attrito reale "
    "di CA/trust e della generazione della wordlist.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Host", "OS", "Install", "Configure"]),
    body_row(["SharpenTool-target (nuovo, calibrazione)", "Ubuntu Server 22.04 LTS",
              "Install_Apache (Apache corrente)",
              "Configure_Apache (sito statico con pagina About/Status e pagina mai linkata, HTTPS self-signed con "
              "header fisso, porta 80 chiusa)"]),
    body_row(["attacker", "Kali Linux 2026.x", "- (mitmproxy, cewl, gobuster gi&agrave; in Kali)", "-"]),
]
story.append(make_table(tool_rows, [30 * mm, 28 * mm, 32 * mm, 80 * mm]))
story.append(Spacer(1, 8))
story.extend(bullets([
    "<b>mitmproxy</b>: tool reale e maturo (dal 2012, ancora attivamente mantenuto), gi&agrave; incluso in Kali "
    "&mdash; nessuna installazione, solo l&#39;uso corretto: generazione della CA, trust, instradamento del "
    "traffico.",
    "<b>cewl</b>: gi&agrave; incluso in Kali, mai usato nei lab precedenti &mdash; genera una wordlist a partire "
    "dal contenuto reale di un sito, invece di affidarsi a una lista generica gi&agrave; pronta.",
    "<b>gobuster</b>: stesso tool gi&agrave; usato in Come da manuale, qui per&ograve; con una wordlist "
    "autoprodotta invece di quella standard di dirb.",
    "<b>SharpenTool-target</b>: un host minimale ma riconoscibile come sito vero (home page + sezione "
    "About/Status), non una pagina di test vuota &mdash; con un header di risposta fisso e un path nascosto, "
    "entrambi valori noti in anticipo usati per verificare il toolkit.",
]))

story.append(P("6. Playbook section", "H2c"))
story.append(P("Nessun componente nuovo: su SharpenTool-target si riusano Install_Apache e Configure_Apache, "
               "esteso con le propriet&agrave; per le pagine aggiuntive e per HTTPS. Nessun ruolo nuovo su "
               "attacker: mitmproxy, cewl e gobuster restano esattamente come li installa la Kali di base, non "
               "c&#39;&egrave; nulla da pre-configurare &mdash; generare la CA e usarla &egrave; compito dello "
               "studente durante il lab, non un&#39;attivit&agrave; di provisioning. Percorso dei playbook "
               "effettivi: catalogo/lab_CPPT/the-toolbox/", "Bodyc"))
pb_rows = [
    head_row(["Componente", "Ruolo", "Tipo", "Cosa fa / installa"]),
    body_row(["SharpenTool-target", "Install_Apache", "Install",
              "Installa Apache (versione corrente) su una VM pulita."]),
    body_row(["SharpenTool-target", "Configure_Apache", "Configure",
              "Pubblica home e pagina About/Status (linkate tra loro) e la pagina /zephyrion/ mai linkata; attiva "
              "HTTPS sulla 443 con certificato self-signed e l&#39;header di risposta X-Toolbox-Check: "
              "TOOLKIT-VERIFIED; chiude HTTP sulla 80; HTTP/2 spento."]),
]
story.append(make_table(pb_rows, [26 * mm, 32 * mm, 20 * mm, 92 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Individuazione del bersaglio di calibrazione", "H3c"))
story.append(P("SharpenTool-target non fa parte dello scope di Meridian: &egrave; sulla stessa LAN "
               "dell&#39;attaccante (198.51.100.0/24), raggiungibile direttamente senza passare dal router.",
               "Bodyc"))
story.extend(code_block([
    "$ nmap -sV 198.51.100.60",
    "Not shown: 998 closed tcp ports (reset)",
    "PORT    STATE SERVICE  VERSION",
    "22/tcp  open  ssh      OpenSSH 8.9p1 Ubuntu 3ubuntu0.18",
    "443/tcp open  ssl/http Apache httpd 2.4.52 ((Ubuntu))",
]))
story.append(P("Risultato: la 22/tcp &egrave; aperta con OpenSSH, la 443/tcp &egrave; aperta con Apache in HTTPS; "
               "la 80/tcp &egrave; chiusa (&egrave; tra le 998 porte non mostrate, riassunte come &ldquo;closed&rdquo; "
               "nell&#39;intestazione) &mdash; ed &egrave; proprio perch&eacute; la 80 &egrave; chiusa che tutto il "
               "traffico di questo lab passa in HTTPS, e serve quindi il proxy intercettante dei passi successivi "
               "per leggerlo in chiaro. Il bersaglio per tutto il lab &egrave; quindi SharpenTool-target, "
               "198.51.100.60.", "Bodyc"))

story.append(P("2. Flag 1 &mdash; setup del proxy intercettante (passo-passo)", "H3c"))
story.append(P("2.1 Avviare mitmproxy per la prima volta", "H3i"))
story.extend(code_block(["mitmproxy --ssl-insecure"]))
story.append(P("Il comando apre un&#39;interfaccia a schermo intero dentro il terminale (interfaccia testuale, si "
               "naviga con la tastiera) e, allo stesso tempo, avvia un server proxy in ascolto sulla porta 8080 di "
               "localhost. L&#39;opzione --ssl-insecure &egrave; necessaria qui: mitmproxy, quando contatta il "
               "server reale dietro di s&eacute;, verifica il certificato di quest&#39;ultimo esattamente come "
               "farebbe un browser; SharpenTool-target per&ograve; espone un certificato self-signed, quindi senza "
               "questa opzione mitmproxy risponderebbe con un errore 502 (&ldquo;Certificate verify failed: "
               "self-signed certificate&rdquo;) anche dopo aver reso fidata la propria CA al passo successivo "
               "&mdash; un problema diverso e separato dalla fiducia che il client deve avere nella CA di "
               "mitmproxy. La prima volta che viene eseguito, mitmproxy genera da s&eacute; una propria CA "
               "(Certificate Authority) e salva i relativi file in ~/.mitmproxy/ &mdash; tra questi, "
               "~/.mitmproxy/mitmproxy-ca-cert.pem &egrave; il certificato pubblico della CA, quello da rendere "
               "fidato al passo successivo. mitmproxy resta aperto e in ascolto: va lasciato cos&igrave; e si "
               "lavora in un secondo terminale per i comandi seguenti.", "Bodyc"))

story.append(P("2.2 Perch&eacute; serve una CA e cosa succede senza", "H3i"))
story.append(P("SharpenTool-target parla HTTPS: il traffico &egrave; cifrato end-to-end tra client e server, "
               "quindi un proxy normale vedrebbe solo byte cifrati, inutili. mitmproxy risolve il problema facendo "
               "da intermediario anche sulla cifratura: verso il client si presenta con un certificato che genera "
               "al volo per il sito richiesto, firmato dalla propria CA; verso il server reale apre una normale "
               "connessione TLS come farebbe qualunque client. Il traffico viene quindi decifrato due volte, una "
               "per lato, con mitmproxy che legge in chiaro nel mezzo. Perch&eacute; questo funzioni senza errori, "
               "il client deve fidarsi della CA di mitmproxy esattamente come si fida di una CA pubblica "
               "riconosciuta: se si prova a instradare traffico nel proxy prima di questo passaggio, la richiesta "
               "fallisce con un errore di certificato non valido (self-signed / non riconosciuto), perch&eacute; "
               "il client non ha alcun motivo di fidarsi di un certificato emesso da una CA che non conosce.",
               "Bodyc"))

story.append(P("2.3 Rendere la CA fidata sul sistema (Kali/Debian)", "H3i"))
story.extend(code_block([
    "sudo cp ~/.mitmproxy/mitmproxy-ca-cert.pem",
    "",
    "/usr/local/share/ca-certificates/mitmproxy-ca-cert.crt",
    "",
    "sudo update-ca-certificates",
]))
story.append(P("Il primo comando copia il certificato della CA nella cartella dove Debian/Kali tengono le CA "
               "aggiuntive (l&#39;estensione va cambiata in .crt perch&eacute; &egrave; quella che "
               "update-ca-certificates si aspetta di trovare l&igrave;). Il secondo comando ricostruisce il bundle "
               "di CA fidate di sistema includendo anche quella appena copiata: da questo momento ogni programma "
               "che si appoggia allo store di CA di sistema (incluso curl, se compilato con le librerie di "
               "sistema) considera valido qualunque certificato firmato da mitmproxy. In alternativa, senza "
               "toccare il sistema, si pu&ograve; dire al singolo comando curl di fidarsi solo di quel certificato "
               "con --cacert ~/.mitmproxy/mitmproxy-ca-cert.pem al posto dei due comandi sopra: pi&ugrave; rapido "
               "per una verifica isolata, ma vale solo per quel comando, non per l&#39;intero sistema.", "Bodyc"))

story.append(P("2.4 Instradare il traffico attraverso il proxy", "H3i"))
story.extend(code_block(["curl --proxy http://127.0.0.1:8080 https://198.51.100.60/"]))
story.append(P("--proxy http://127.0.0.1:8080 dice a curl di non contattare SharpenTool-target direttamente, ma di "
               "inviare la richiesta a mitmproxy, in ascolto in locale su quella porta (quella aperta al passo "
               "2.1); &egrave; mitmproxy a occuparsi poi di contattare per davvero 198.51.100.60 e restituire la "
               "risposta a curl, intercettando tutto nel mezzo. Con la CA fidata (passo 2.3) la richiesta va a "
               "buon fine e stampa l&#39;HTML della pagina come se il proxy non ci fosse; senza, torna l&#39;errore "
               "di certificato descritto al punto 2.2. Lo stesso principio vale per instradare un browser intero "
               "nel proxy, impostando lo stesso host/porta nelle sue impostazioni di rete, invece che per un "
               "singolo comando curl.", "Bodyc"))

story.append(P("2.5 Leggere il flow intercettato nell&#39;interfaccia di mitmproxy", "H3i"))
story.append(P("Non appena la richiesta del passo 2.4 va a buon fine, nella finestra dove gira mitmproxy (passo "
               "2.1) compare una nuova riga: un &ldquo;flow&rdquo;, cio&egrave; una coppia richiesta/risposta "
               "intercettata, con metodo, URL e status code. Con le freccette si seleziona quella riga e si preme "
               "Invio per aprirne il dettaglio; dentro il dettaglio si passa tra le sezioni Request e Response con "
               "Tab, e dentro la sezione Response sono elencati tutti gli header della risposta decifrata &mdash; "
               "compreso X-Toolbox-Check: TOOLKIT-VERIFIED, un header invisibile a chi osserva il traffico in "
               "rete, perch&eacute; viaggia cifrato dentro l&#39;HTTPS, leggibile qui solo perch&eacute; mitmproxy "
               "l&#39;ha decifrato per noi. Con q si torna alla lista dei flow, con q di nuovo (o Ctrl+C) si esce "
               "dal programma quando il lab &egrave; completato &rarr; FLAG{TOOLKIT-VERIFIED}.", "Bodyc"))

story.append(P("3. Flag 2 &mdash; wordlist su misura con cewl e gobuster (passo-passo)", "H3c"))
story.append(P("3.1 Generare la wordlist con cewl", "H3i"))
story.extend(code_block(["cewl --lowercase https://198.51.100.60/ -w toolbox-wordlist.txt"]))
story.append(P("cewl (Custom Word List generator) visita l&#39;URL indicato, ne legge il testo della pagina "
               "(titoli, paragrafi, parole usate nel contenuto) e con -w toolbox-wordlist.txt salva ogni parola "
               "unica trovata in quel file, una per riga: il risultato &egrave; una wordlist pensata apposta per "
               "questo sito, non una lista generica. --lowercase scrive tutte le parole in minuscolo, come di "
               "solito sono i percorsi web; cewl inoltre separa le parole su ogni carattere che non &egrave; una "
               "lettera. Sulla pagina About/Status di SharpenTool-target compare il nome di un modulo interno, "
               "&ldquo;Zephyrion&rdquo;: cewl lo raccoglie come una qualunque altra parola del testo e, con "
               "--lowercase, lo scrive nel file come &ldquo;zephyrion&rdquo; &mdash; una wordlist generica come "
               "quella di dirb usata in &ldquo;Come da manuale&rdquo; non conterrebbe mai questa parola, "
               "perch&eacute; non &egrave; un termine comune, &egrave; specifico di questo sito.", "Bodyc"))

story.append(P("3.2 Content discovery con gobuster usando la wordlist appena creata", "H3i"))
story.extend(code_block(["gobuster dir -u https://198.51.100.60/ -w toolbox-wordlist.txt -k -f"]))
story.append(P("dir seleziona la modalit&agrave; di gobuster che cerca percorsi/directory su un sito web "
               "(bruteforce di URL). -u indica il bersaglio, -w la wordlist da provare &mdash; qui quella appena "
               "generata con cewl, non una wordlist standard. -k dice a gobuster di ignorare l&#39;errore di "
               "certificato self-signed di SharpenTool-target (lo stesso tipo di certificato non riconosciuto "
               "visto al punto 2.2, ma qui non interessa intercettare il traffico, solo raggiungere il sito, "
               "quindi si pu&ograve; semplicemente ignorare l&#39;avviso invece di passare da mitmproxy). -f "
               "aggiunge una &ldquo;/&rdquo; in fondo a ogni tentativo: le directory su questo server rispondono "
               "comunque con un redirect 301 se richieste senza slash finale, e gobuster lo segnala regolarmente "
               "come hit anche in quel caso &mdash; con -f gobuster chiede invece subito il percorso con lo slash "
               "finale, ottenendo stavolta un 200 diretto dal server al posto del redirect: l&#39;endpoint si "
               "trova in entrambi i casi, -f serve solo a rendere l&#39;output pi&ugrave; diretto da leggere. "
               "gobuster prova ogni parola della wordlist come se fosse un percorso (es. /zephyrion/, /status/...) "
               "e segnala quelli che il server riconosce.", "Bodyc"))

story.append(P("3.3 Leggere l&#39;output", "H3i"))
story.append(P("gobuster stampa una riga per ogni percorso trovato, con il relativo status code (es. Status: "
               "200). Tra i risultati compare /zephyrion/, con status 200: un endpoint mai linkato da nessuna "
               "pagina visibile del sito, irraggiungibile con una wordlist generica, scoperto solo perch&eacute; "
               "la wordlist costruita al punto 3.1 conteneva proprio il termine &ldquo;zephyrion&rdquo; letto dal "
               "contenuto reale del sito &rarr; FLAG{ZEPHYRION}.", "Bodyc"))

story.append(P("4. Toolkit verificato", "H3c"))
story.append(P("Entrambe le flag confermano che scanner, proxy e wordlist restituiscono esattamente quanto atteso "
               "contro un bersaglio di cui gi&agrave; conoscevi la risposta: il toolkit &egrave; pronto per essere "
               "usato su un target vero, non solo installato.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
