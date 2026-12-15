# -*- coding: utf-8 -*-
# Genera docs/labs/risk-language/risk-language_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py risk-language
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

LAB_DIR = lab_dir("risk-language")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("risk-language", "risk-language-topology")
DIAGRAM_NET = diagram("risk-language", "risk-language-topology-network-only")
OUT_PDF = os.path.join(LAB_DIR, "risk-language_explanation.pdf")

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
    "CellMono": ParagraphStyle("CellMono", fontName="Courier", fontSize=8, leading=11.5, textColor=INK),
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

story.append(P("Il linguaggio del rischio &mdash; Explanation", "H1c"))
story.append(P("<b>Ruolo</b>: Penetration Tester &mdash; tier <b>va</b> (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("<b>Lab id</b>: risk-language &middot; <b>Difficolt&agrave;</b>: Base &middot; "
               "<b>Durata stimata</b>: ~1.5h-2h", "Meta"))
story.append(P("<b>Lab component</b>: lxr:net-perimeter (condiviso con &ldquo;Primo contatto&rdquo; e &ldquo;Come "
               "da manuale&rdquo;)", "Meta"))
story.append(Spacer(1, 6))
story.append(HRFlowable(width="100%", thickness=0.75, color=LINE, spaceAfter=10))

story.append(P("1. Schermata del lab (Avvia lab)", "H2c"))
story.append(P("Screenshot reale della pagina di briefing cos&igrave; come appare oggi in piattaforma (versione "
               "HTB-restyled). La pagina &egrave; un mock-up concettuale: non c&#39;&egrave; un ambiente live dietro. "
               "Come per i lab precedenti, nessun dato tecnico &egrave; gi&agrave; pronto da leggere nel testo: ogni "
               "finding deve emergere da un comando eseguito davvero sul target (vedi sezione 7).", "Bodyc"))
story.append(fitted_image(SCREENSHOT, 160 * mm, 95 * mm))
story.append(Spacer(1, 10))

story.append(P("2. Infrastruttura", "H2c"))
story.append(P("Questo lab riusa l&#39;ambiente di &ldquo;Primo contatto&rdquo; e &ldquo;Come da manuale&rdquo; "
               "(stesso lxr:net-perimeter): stessi host, stessa rete, stesso scope dichiarato (203.0.113.0/28). "
               "Nessuna macchina nuova, nessun nuovo segmento. L&#39;unica differenza riguarda meridian-web01: "
               "viene installato MySQL Server 5.7.17 (pacchetti ufficiali dell&#39;archivio storico MySQL per "
               "Ubuntu 16.04, bloccati con apt-mark hold come OpenSSH/Apache), in ascolto su tutte le interfacce "
               "con l&#39;account root privo di password &mdash; un errore di hardening reale, mai corretto dopo "
               "l&#39;installazione iniziale, non costruito ad hoc. Apache continua a pubblicare il sito vetrina "
               "di Meridian (home con i prodotti, catalogo /prodotti/ con una scheda per prodotto, pagina "
               "/contatti/ e foglio di stile /stile.css), esattamente come nei lab precedenti: questo lab non lo "
               "tocca. Il riuso &egrave; solo infrastrutturale: non serve aver completato i lab precedenti, questo "
               "lab verifica da s&eacute; scope e target (sezione 7).", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 95 * mm))
story.append(P("Stessa topologia di Primo contatto, rete e host identici &mdash; diagramma sorgente editabile in "
               "risk-language-topology.drawio (in questa stessa cartella): una copia di "
               "docs/labs/first-contact/first-contact-topology.drawio con le differenze evidenziate in rosso "
               "sulla card di meridian-web01, sullo stesso schema Install &rarr; Configure gi&agrave; usato per "
               "Apache/SSH &mdash; la nuova coppia Install_MySQL_Server / Configure_MySQL_Server.", "Caption"))
story.append(fitted_image(DIAGRAM_NET, 160 * mm, 95 * mm))
story.append(P("Vista equivalente senza componenti &mdash; copia dedicata per questo lab in "
               "risk-language-topology-network-only.drawio (in questa stessa cartella), con la stessa uscita verso "
               "internet di Primo contatto/Come da manuale (NAT da eth0 per il solo segmento dell&#39;analista). "
               "Le flag di questo lab si risolvono comunque con il file locale di searchsploit e con nmap, "
               "senza consultare NVD dal vivo.",
               "Caption"))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: la narrativa non fa alcun riferimento ai lab precedenti &mdash; nessun "
    "&ldquo;da quando hai...&rdquo;, nessun collegamento alla trama di Primo contatto o Come da manuale. Solo "
    "l&#39;infrastruttura tecnica &egrave; condivisa (sezione 2); la storia che il giocatore legge &egrave; "
    "autonoma.",
    "<b>La prima skill di comunicazione della serie (S7)</b>: i lab precedenti chiedevano di trovare e "
    "classificare finding; questo chiede, per la prima volta, di decidere cosa comunicare per primo a chi non "
    "&egrave; tecnico &mdash; non solo di trovarlo.",
    "<b>L&#39;analisi di exploitability nelle note della flag 2</b> (non valutata) collega la CVE a un danno di "
    "business concreto &mdash; &ldquo;un attaccante potrebbe interrompere il checkout durante le ore di "
    "punta&rdquo; &mdash; senza mai eseguire davvero l&#39;attacco: resta tier va.",
    "<b>Nessuna exploitation</b>: lo script di controllo (mysql-empty-password) si ferma a confermare che "
    "l&#39;account non ha password &mdash; mai un login reale nel database.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "<b>Riuso totale dell&#39;infrastruttura esistente</b>: zero macchine nuove, zero segmenti nuovi &mdash; solo "
    "un servizio in pi&ugrave; su un host gi&agrave; provisionato.",
    "<b>Account root senza password</b>: errore di hardening comune e realistico (mai cambiato dal default dopo "
    "l&#39;installazione) &mdash; stessa narrativa di fondo di OpenSSH/Apache, letta su un servizio diverso.",
    "<b>MySQL Server 5.7.17</b>: &egrave; il limite superiore esatto del range colpito da CVE-2017-3599, "
    "verificata direttamente sull&#39;API NVD prima di sceglierla.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda (flag)", "Risposta"]),
    [Paragraph("1", styles["Cell"]),
     Paragraph("Scansionando tutte le porte di meridian-web01 trovi un nuovo servizio in ascolto sulla 3306. "
               "Quale versione esatta di MySQL identifica il banner?", styles["Cell"]),
     Paragraph("FLAG{5.7.17}", styles["CellMono"])],
    [Paragraph("2", styles["Cell"]),
     Paragraph("Quale CVE specifica affligge MySQL 5.7.17, permettendo una negazione di servizio "
               "pre-autenticazione tramite un pacchetto di autenticazione malformato? Nelle note, annota anche "
               "come un attaccante potrebbe sfruttarla per causare danno a Meridian.", styles["Cell"]),
     Paragraph("FLAG{CVE-2017-3599}", styles["CellMono"])],
    [Paragraph("3", styles["Cell"]),
     Paragraph("Uno script di controllo (mysql-empty-password) rivela un account senza password. Quale?",
               styles["Cell"]),
     Paragraph("FLAG{ROOT}", styles["CellMono"])],
    [Paragraph("4", styles["Cell"]),
     Paragraph("Hai due finding aperti su questo servizio: la CVE DoS (disponibilit&agrave;) e l&#39;account "
               "root senza password (accesso completo ai dati ordini). Quale dei due apriresti per primo "
               "nell&#39;executive summary al CEO?", styles["Cell"]),
     Paragraph("FLAG{EMPTY-ROOT-PASSWORD}", styles["CellMono"])],
]
story.append(make_table(flag_rows, [14 * mm, 108 * mm, 48 * mm]))
story.append(Spacer(1, 8))
story.append(P("<i>Flag 4: &egrave; accettata qualunque risposta equivalente che soddisfi la regola di verifica "
               "descritta nella lab solution; la forma qui sopra &egrave; la risposta di riferimento.</i>",
               "Bodyc"))
story.append(P("Mappatura ECSF: Task T1 &ldquo;Identify, analyse and assess technical and organisational "
               "cybersecurity vulnerabilities&rdquo; &middot; Skill S7 &ldquo;Communicate, present and report to "
               "relevant stakeholders&rdquo;, S9 &ldquo;Conduct technical analysis and reporting&rdquo; &middot; "
               "Knowledge K10 &ldquo;Computer systems vulnerabilities&rdquo;, K11 &ldquo;Cybersecurity "
               "recommendations and best practices&rdquo;.", "Bodyc"))
story.append(P("Perch&eacute; questi obiettivi", "H3i"))
story.extend(bullets([
    "<b>Flag 1 (discovery)</b>: una scansione completa delle porte &mdash; non solo quelle gi&agrave; note da "
    "Primo contatto &mdash; serve a trovare davvero il servizio nuovo, non a ricordarselo.",
    "<b>Flag 2 (CVE + exploitability)</b>: identificare la CVE &egrave; lavoro gi&agrave; visto; la novit&agrave; "
    "&egrave; nelle note non valutate, dove lo studente deve ragionare su un impatto di business concreto, non "
    "solo tecnico.",
    "<b>Flag 3 (hardening)</b>: uno script di controllo passivo, mai un login reale &mdash; coerente col tier va.",
    "<b>Flag 4 (priorit&agrave;, il cuore S7)</b>: costringe a scegliere tra due finding legittimi e a "
    "giustificare la scelta in termini di impatto sul business, non di punteggio CVSS &mdash; l&#39;account "
    "senza password vale pi&ugrave; della CVE perch&eacute; porta ad accesso completo ai dati ordini, non solo a "
    "un&#39;interruzione di servizio.",
    "<b>Nessuna flag richiede exploitation reale</b>: la conferma dell&#39;esposizione basta, coerente col tier "
    "va.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Componente", "OS / Tecnologia", "Install", "Configure"]),
    body_row(["meridian-web01 (target, in scope)", "Ubuntu Server 22.04 LTS",
              "Install_MySQL_Server (MySQL Server 5.7.17)", "Configure_MySQL_Server"]),
    body_row(["attacker", "Kali Linux 2026.x", "nessun tool nuovo (nmap gi&agrave; presente)", "&mdash;"]),
]
story.append(make_table(tool_rows, [36 * mm, 36 * mm, 50 * mm, 48 * mm]))
story.append(Spacer(1, 8))
story.append(P("Perch&eacute; proprio questi tool/OS/configurazioni", "H3i"))
story.extend(bullets([
    "<b>MySQL Server 5.7.17</b>: scaricato dall&#39;archivio storico ufficiale di MySQL, bloccato con apt-mark "
    "hold cos&igrave; che un aggiornamento successivo del sistema non lo sovrascriva.",
    "<b>Configure_MySQL_Server</b>: imposta il bind su tutte le interfacce e lascia l&#39;account root senza "
    "password &mdash; configurazione di default mai rivista, non un artefatto costruito apposta per far quadrare "
    "il lab.",
    "<b>Nessun tool nuovo sull&#39;attacker</b>: nmap (gi&agrave; presente nella Kali dell&#39;attacker) include "
    "di serie lo script mysql-empty-password usato per la flag 3.",
]))

story.append(P("6. Playbook section", "H2c"))
story.append(P("Ruoli Ansible nuovi per questo lab. Tutti gli altri (quelli di Apache/SSH, router e attacker "
               "gi&agrave; presenti) restano invariati rispetto ai lab precedenti &mdash; vedi quei documenti per "
               "il dettaglio. Percorso dei playbook effettivi: catalogo/lab_CPPT/risk-language/", "Bodyc"))
pb_rows = [
    head_row(["Componente", "Ruolo", "Tipo", "Cosa fa / installa"]),
    body_row(["meridian-web01", "Install_MySQL_Server", "Install",
              "Scarica dall&#39;archivio storico ufficiale MySQL i pacchetti 5.7.17 per Ubuntu 16.04, ne verifica "
              "l&#39;integrit&agrave;, li installa e li blocca con apt-mark hold."]),
    body_row(["meridian-web01", "Configure_MySQL_Server", "Configure",
              "Imposta il bind su tutte le interfacce e lascia l&#39;account root senza password &mdash; "
              "configurazione di default mai rivista dopo l&#39;installazione."]),
]
story.append(make_table(pb_rows, [26 * mm, 36 * mm, 20 * mm, 88 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Verifica dello scope", "H3c"))
story.append(P("Stesso cliente e stesso blocco autorizzato (203.0.113.0/28) dei lab precedenti &mdash; ma la "
               "verifica qui sotto &egrave; autosufficiente: non serve averli fatti per completare questo.",
               "Bodyc"))
story.extend(code_block(["nmap -sV -p- 203.0.113.10"]))
story.append(P("Risultato: oltre alle porte 22 e 80 gi&agrave; note, compare una nuova porta 3306 aperta. Il "
               "target resta meridian-web01, 203.0.113.10.", "Bodyc"))

story.append(P("2. Flag 1 &mdash; identificazione del servizio", "H3c"))
story.append(P("Il banner restituito dalla scansione precedente identifica <font face=\"Courier\" size=\"9.5\">"
               "3306/tcp open mysql MySQL 5.7.17</font> &rarr; FLAG{5.7.17}.", "Bodyc"))

story.append(P("3. Flag 2 &mdash; identificazione CVE ed exploitability", "H3c"))
story.extend(code_block(["searchsploit mysql 5.7.17"]))
story.extend(code_block([
    " Exploit Title                                 |  Path",
    "----------------------------------------------- ------------------------",
    "MySQL < 5.6.35 / < 5.7.17 - Integer Overflow   | multiple/dos/41954.py",
    "MySQL < 5.6.35 / < 5.7.17 - Integer Overflow   | multiple/dos/41954.py",
]))
story.append(P("Il risultato sono due righe identiche, stesso EDB-ID 41954: non &egrave; un difetto di questo "
               "ambiente, &egrave; una duplicazione presente nel database di Exploit-DB stesso, che contiene la "
               "voce 41954 due volte con solo il campo categoria diverso (Denial of Service (DoS) e Integer "
               "Overflow) &mdash; non sono due exploit diversi, quindi non c&#39;&egrave; da scegliere quale "
               "delle due righe sia quella giusta. Il titolo di Exploit-DB non riporta alcun numero CVE, solo il "
               "nome della vulnerabilit&agrave; e il range di versioni colpite.", "Bodyc"))
story.extend(code_block(["searchsploit -x 41954"]))
story.extend(code_block([
    "  Exploit: MySQL < 5.6.35 / < 5.7.17 - Integer Overflow",
    "      URL: https://www.exploit-db.com/exploits/41954",
    "     Path: /usr/share/exploitdb/exploits/multiple/dos/41954.py",
    "    Codes: CVE-2017-3599",
    " Verified: True",
]))
story.append(P("Il flag -x stampa prima questa intestazione, generata da searchsploit stesso: il CVE compare "
               "gi&agrave; nel campo Codes: CVE-2017-3599. Solo pi&ugrave; sotto, aprendo il file dell&#39;exploit "
               "cos&igrave; come Exploit-DB lo distribuisce, lo stesso CVE compare di nuovo nel commento in testa "
               "al codice:", "Bodyc"))
story.extend(code_block(["# CVE : CVE-2017-3599"]))
story.append(P("&mdash; integer overflow nel sottocomponente Pluggable Auth, sfruttabile da remoto senza "
               "autenticazione tramite un pacchetto di autenticazione malformato, con impatto di negazione di "
               "servizio (CVSS v3.0 7.5, High) &rarr; FLAG{CVE-2017-3599}. Nota: il &ldquo;&lt;&rdquo; nel titolo "
               "di Exploit-DB &egrave; impreciso &mdash; per NVD il range colpito include anche la 5.7.17 stessa, "
               "non solo le versioni strettamente precedenti. Nelle note (non valutate): un attaccante potrebbe "
               "inviare ripetuti pacchetti malformati per mandare in hang/crash il servizio MySQL, interrompendo "
               "il processing degli ordini proprio nelle ore di punta &mdash; danno di disponibilit&agrave;, non "
               "di dati.", "Bodyc"))

story.append(P("4. Flag 3 &mdash; audit hardening credenziali", "H3c"))
story.extend(code_block(["nmap --script mysql-empty-password -p 3306 203.0.113.10"]))
story.append(P("Lo script conferma che l&#39;account root accetta l&#39;accesso senza password, senza mai "
               "eseguire un login reale &rarr; FLAG{ROOT}.", "Bodyc"))

story.append(P("5. Flag 4 &mdash; priorit&agrave; per l&#39;executive summary", "H3c"))
story.append(P("Due finding legittimi sullo stesso servizio: la CVE DoS (solo disponibilit&agrave;, il servizio "
               "torna su dopo il crash) e l&#39;account root senza password (chiunque pu&ograve; leggere o "
               "modificare l&#39;intero database ordini, in ogni momento, senza lasciare traccia di un attacco). "
               "Per un retailer il danno di un accesso completo e silenzioso ai dati clienti supera quello di "
               "un&#39;interruzione temporanea &rarr; FLAG{EMPTY-ROOT-PASSWORD}.", "Bodyc"))
story.append(P("Verifica della risposta", "H3c"))
story.append(P("La domanda &egrave; volutamente aperta e FLAG{EMPTY-ROOT-PASSWORD} &egrave; la risposta di "
               "riferimento, non l&#39;unica formulazione accettata. &Egrave; corretta qualunque risposta che "
               "soddisfi tutte e due queste condizioni:", "Bodyc"))
story.extend(bullets([
    "sceglie come priorit&agrave; l&#39;account root senza password, non la CVE DoS;",
    "motiva la scelta con l&#39;accesso completo e silenzioso ai dati ordini che quell&#39;account permette, "
    "contro la sola interruzione temporanea di servizio della CVE.",
]))
story.append(P("Non conta la forma esatta della stringa: FLAG{ROOT-SENZA-PASSWORD} o "
               "FLAG{ACCOUNT-ROOT-SENZA-PASSWORD} accompagnate dalla motivazione corretta vanno accettate allo "
               "stesso modo; al contrario, scegliere la CVE come priorit&agrave; &egrave; sbagliato "
               "indipendentemente dalla stringa usata. FLAG{ROOT} da solo non va accettato qui: &egrave; la "
               "risposta della flag 3, che chiede quale account &mdash; la flag 4 chiede invece quale finding "
               "ha priorit&agrave;, quindi la risposta deve nominare il problema (l&#39;account root senza "
               "password), non solo il nome dell&#39;account.", "Bodyc"))

story.append(P("6. Report finale", "H3c"))
story.append(P("Tabella finding &rarr; impatto &rarr; raccomandazione, pronta per un lettore non tecnico: "
               "l&#39;account root senza password &egrave; la priorit&agrave; assoluta (accesso completo e "
               "silenzioso ai dati ordini, va corretto subito con una password e un utente applicativo dedicato); "
               "la CVE DoS resta una priorit&agrave; secondaria di patching (aggiornamento a una versione MySQL "
               "corrente, disponibilit&agrave; del servizio durante i picchi di traffico).", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
