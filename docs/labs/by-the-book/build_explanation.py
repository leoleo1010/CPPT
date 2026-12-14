# -*- coding: utf-8 -*-
# Genera docs/labs/by-the-book/by-the-book_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py by-the-book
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

LAB_DIR = lab_dir("by-the-book")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("by-the-book", "by-the-book-topology")
DIAGRAM_NET = diagram("first-contact", "first-contact-topology-network-only")
OUT_PDF = os.path.join(LAB_DIR, "by-the-book_explanation.pdf")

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
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PANEL]),
    ]))
    return t


story = []

story.append(P("Come da manuale &mdash; Explanation", "H1c"))
story.append(P("Ruolo: Penetration Tester &mdash; tier va (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("Lab id: by-the-book &middot; Difficolt&agrave;: Base &middot; Durata stimata: ~2h-2.5h", "Meta"))
story.append(P('Lab component: <font face="Courier" size="10.5">lxr:net-perimeter</font> (condiviso con '
               '&ldquo;Primo contatto&rdquo;)', "Meta"))

story.append(P("1. Schermata del lab (Avvia lab)", "H2c"))
story.append(P("Screenshot reale della pagina di briefing cos&igrave; come appare oggi in piattaforma (versione "
               "HTB-restyled). La pagina &egrave; un mock-up concettuale: non c&#39;&egrave; un ambiente live dietro. "
               "Come per Primo contatto, nessun dato tecnico &egrave; gi&agrave; pronto da leggere nel testo: ogni "
               "finding deve emergere da un comando eseguito davvero sul target (vedi sezione 7).", "Bodyc"))
story.append(fitted_image(SCREENSHOT, 160 * mm, 95 * mm))
story.append(Spacer(1, 10))

story.append(P("2. Infrastruttura", "H2c"))
story.append(P('Questo lab riusa esattamente l&#39;ambiente di &ldquo;Primo contatto&rdquo; (stesso '
               '<font face="Courier" size="10.5">lxr:net-perimeter</font>): stessi host, stessa rete, stesso scope '
               "dichiarato (203.0.113.0/28). Non viene provisionata alcuna macchina nuova. L&#39;unica differenza di "
               'configurazione riguarda meridian-web01: <font face="Courier" size="10.5">Configure_Apache</font>, '
               "che pubblica il sito vetrina di Meridian (home con i prodotti, catalogo /prodotti/ con una scheda "
               "per prodotto, pagina /contatti/ e foglio di stile /stile.css), ora abilita anche "
               '<font face="Courier" size="10.5">mod_status</font> (endpoint '
               '<font face="Courier" size="10.5">/server-status</font>), lasciato senza restrizioni di accesso '
               "&mdash; il dettaglio che rende reale l&#39;obiettivo 4 di content discovery (sezione 4). Tutto il "
               'resto &mdash; OS, servizi, interfacce, confine di scope &mdash; resta identico a quanto gi&agrave; '
               'documentato in <font face="Courier" size="10.5">docs/labs/first-contact/</font>. Il riuso &egrave; '
               "solo infrastrutturale: completare &ldquo;Primo contatto&rdquo; non &egrave; un prerequisito, questo "
               "lab verifica da s&eacute; lo scope e il target (sezione 7).", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(P('Stessa topologia di Primo contatto, rete e host identici &mdash; diagramma sorgente editabile in '
               '<font face="Courier" size="10">by-the-book-topology.drawio</font> (in questa stessa cartella): una '
               'copia di <font face="Courier" size="10">docs/labs/first-contact/first-contact-topology.drawio</font> '
               'con alcune differenze: il bordo rosso su <font face="Courier" size="10">Configure_Apache</font> e su '
               '<font face="Courier" size="10">Configure_OpenSSH_Server</font> (i due componenti toccati per '
               "abilitare mod_status e garantire la chiave host ECDSA), e la numerazione reale delle interfacce "
               "del router, corretta rispetto a un errore nel documento di &ldquo;Primo contatto&rdquo;: "
               '<font face="Courier" size="10">eth1</font> verso la rete attaccante, '
               '<font face="Courier" size="10">eth2</font> verso la rete Meridian &mdash; '
               '<font face="Courier" size="10">eth0</font>, l&#39;interfaccia di gestione del range, '
               '&egrave; anche l&#39;uscita su cui VyOS maschera il traffico verso Internet (la piattaforma non prevede '
               'una quarta interfaccia dedicata a una WAN).', "Caption"))
story.append(fitted_image(DIAGRAM_NET, 160 * mm, 100 * mm))
story.append(P('Vista equivalente senza componenti, stesso file sorgente di Primo contatto '
               '(<font face="Courier" size="10">first-contact-topology-network-only.drawio</font>).', "Caption"))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3i"))
story.extend(bullets([
    "<b>Episodio a s&eacute;</b>: la narrativa non fa alcun riferimento a Primo contatto &mdash; nessun "
    "collegamento alla sua trama. Solo l&#39;infrastruttura tecnica &egrave; condivisa (sezione 2); questo lab si "
    "risolve per intero senza averlo mai fatto.",
    "<b>Non pi&ugrave; un esercizio di sola lettura di standard</b>: ogni finding nuovo nasce da un comando reale "
    "lanciato contro il target, non da una domanda di cultura generale scollegata dal lab &mdash; coerente con "
    "l&#39;obiettivo di farlo sembrare lavoro da analista, non un quiz.",
    "<b>La flag di sintesi finale (#5)</b> tiene viva l&#39;identit&agrave; originale del lab &mdash; &ldquo;tradurre "
    "in linguaggio da auditor&rdquo; &mdash; perch&eacute; obbliga a classificare i quattro finding raccolti oggi "
    "per famiglia di controllo, lasciando esplicitamente aperto quello che non rientra in nessuna delle due. Chi ha "
    "gi&agrave; completato Primo contatto pu&ograve; estendere lo stesso esercizio alle sue due CVE, ma non &egrave; "
    "richiesto per rispondere qui.",
    "<b>Nessuna exploitation</b>: il lab resta di tier va (CREST CPSA, &ldquo;Practitioner&rdquo;, supervisionato) "
    "&mdash; anche gli strumenti nuovi (ssh-audit, nikto, gobuster) sono strumenti di auditing/enumerazione passiva, "
    "non di attacco.",
]))
story.append(P("Infrastrutturali", "H3i"))
story.extend(bullets([
    "<b>Riuso totale dell&#39;infrastruttura di Primo contatto</b>: nessuna nuova VM, nessun nuovo segmento di rete "
    "&mdash; zero costo aggiuntivo di provisioning, coerente con un lab &ldquo;da scrivania pi&ugrave; verifica "
    "mirata&rdquo; pi&ugrave; che un nuovo assessment completo da zero.",
    "<b>Un&#39;unica aggiunta, deliberatamente minima</b>: mod_status abilitato su meridian-web01 senza restrizioni "
    "&egrave; un errore di configurazione comune e realistico (modulo lasciato attivo dopo il setup iniziale, mai "
    "rimosso), non un artefatto costruito apposta per far quadrare il lab.",
    "<b>Stessi binari di Primo contatto</b> (OpenSSH 7.2p2, Apache 2.4.18, gi&agrave; fissati per le due CVE): i "
    "nuovi finding (algoritmi deboli, header mancanti) emergono dal fatto che quei servizi non sono mai stati "
    "sottoposti a un hardening successivo all&#39;installazione &mdash; stessa narrativa di fondo, letta da "
    "un&#39;angolazione diversa (configurazione, non patch mancanti).",
    "<b>Nessun nuovo tool o configurazione su router o ansible-control</b>: ssh-audit, nikto e gobuster sono "
    "strumenti gi&agrave; presenti nella Kali di questo range, non pacchetti aggiuntivi da installare &mdash; per "
    "restare minimale.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [
    head_row(["#", "Domanda (flag)", "Risposta"]),
    body_row(["1",
              "Lanciando ssh-audit contro l&#39;OpenSSH 7.2p2 di meridian-web01, quale algoritmo host-key viene "
              "segnalato [fail] per l&#39;uso di curve ellittiche sospettate di essere compromesse dalla NSA?",
              "FLAG{ECDSA-SHA2-NISTP256}"]),
    body_row(["2",
              "Scansionando le porte web di meridian-web01 trovi la 80 aperta e la 443 chiusa. Per un retailer in "
              "ambito PCI DSS, quale controllo di sicurezza risulta quindi completamente assente sul sito verso i "
              "clienti?",
              "FLAG{NO-TLS}"]),
    body_row(["3",
              "Controllando gli header HTTP di risposta di meridian-web01 con nikto, l&#39;avviso segnala un header "
              "di sicurezza deprecato e consiglia una Content-Security-Policy in sostituzione. Qual &egrave; il nome "
              "esatto dell&#39;header che risulta assente (non il meccanismo alternativo che nikto suggerisce)?",
              "FLAG{X-FRAME-OPTIONS}"]),
    body_row(["4",
              "Eseguendo una content discovery su meridian-web01, trovi un endpoint diagnostico di default di "
              "Apache mai disabilitato dopo l&#39;installazione, che espone dati live su connessioni e worker. "
              "Qual &egrave; il suo path?",
              "FLAG{SERVER-STATUS}"]),
    body_row(["5",
              "Hai raccolto quattro finding in questo lab. Due sono difetti di configurazione che rientrano nella "
              "famiglia System and Information Integrity (SI) di NIST SP 800-53 - ma uno riguarda la protezione dei "
              "dati in transito e appartiene a una famiglia completamente diversa. Quale?",
              "FLAG{SC}"]),
]
story.append(make_table(flag_rows, [10 * mm, 115 * mm, 45 * mm]))
story.append(P("<i>Flag 5: &egrave; accettata qualunque risposta equivalente che soddisfi la regola di verifica "
               "descritta nella lab solution; la forma qui sopra &egrave; la risposta di riferimento.</i>", "Bodyc"))
story.append(Spacer(1, 8))
story.append(P('Mappatura ECSF: Task T3 &ldquo;Test systems and operations compliance with regulatory '
               'standards&rdquo;, T8 &ldquo;Deploy penetration testing tools and test programs&rdquo; &middot; '
               'Skill S8 &ldquo;Use penetration testing tools effectively&rdquo;, S9 &ldquo;Conduct technical '
               'analysis and reporting&rdquo; &middot; Knowledge K8 &ldquo;Penetration testing tools&rdquo;, K11 '
               '&ldquo;Cybersecurity recommendations and best practices&rdquo;.', "Bodyc"))

story.append(P("Perch&eacute; questi obiettivi", "H3i"))
story.extend(bullets([
    "<b>Flag 1 (ssh-audit)</b>: invece di una domanda di cultura generale su un framework, il finding nasce da un "
    "comando reale lanciato contro OpenSSH 7.2p2 &mdash; lo studente impara un tool nuovo "
    "(configuration/hardening auditing), distinto dal semplice version fingerprinting gi&agrave; fatto in Primo "
    "contatto.",
    "<b>Flag 2 (niente TLS)</b>: collega un fatto tecnico verificabile (porta 443 chiusa) a un requisito di "
    "compliance concreto (PCI DSS, cifratura dei dati in transito) &mdash; rilevante perch&eacute; Meridian &egrave; "
    "un e-commerce.",
    "<b>Flag 3 (header mancante)</b>: introduce un angolo di auditing diverso &mdash; configurazione lato "
    "applicativo, non versione del servizio &mdash; con uno strumento nuovo (nikto).",
    "<b>Flag 4 (content discovery)</b>: prima content discovery del percorso (gobuster); il finding (mod_status "
    "esposto) &egrave; un errore di configurazione reale, non un CVE, a differenza di tutto quanto visto finora.",
    "<b>Flag 5 (sintesi)</b>: obbliga a classificare i quattro finding raccolti in questo lab per famiglia di "
    "controllo &mdash; &egrave; la flag che restituisce al lab la sua identit&agrave; originale di &ldquo;traduzione "
    "in linguaggio da auditor&rdquo;, e richiede di accorgersi che la cifratura in transito non &egrave; un problema "
    "di patch (famiglia SI) ma di comunicazioni protette (famiglia SC) &mdash; un errore di classificazione comune "
    "per un analista junior. Chi ha gi&agrave; completato Primo contatto pu&ograve; applicare la stessa lettura alle "
    "sue due CVE, ma la flag si risolve comunque senza quel lab.",
    "Nessuna flag richiede exploitation: tutti gli strumenti usati sono di auditing/enumerazione passiva, coerenti "
    "con il tier va.",
    "Difficolt&agrave; &ldquo;Base&rdquo; ma durata salita a ~2h-2.5h rispetto alla versione precedente del lab: "
    "cinque obiettivi pratici pi&ugrave; la sintesi finale pesano pi&ugrave; delle tre domande originali, pur "
    "restando alla portata di un primo/secondo lab del percorso.",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Componente", "OS / Tecnologia", "Install", "Configure"]),
    body_row(["meridian-web01 (target, in scope)", "Ubuntu Server 22.04 LTS",
              "Apache 2.4.18, OpenSSH 7.2p2 (dal menu)",
              "Configure_Legacy_Apt_Source, Configure_Apache (sito vetrina di Meridian + mod_status), "
              "Configure_OpenSSH_Server (+ chiave ECDSA)"]),
    body_row(["attacker", "Kali Linux 2026.x", "- (ssh-audit, nikto, gobuster gi&agrave; in Kali)",
              "Configure_Dirb_Wordlists (per gobuster)"]),
]
story.append(make_table(tool_rows, [34 * mm, 30 * mm, 36 * mm, 70 * mm]))
story.append(Spacer(1, 8))
story.append(P("Perch&eacute; proprio questi tool/OS/configurazioni", "H3i"))
story.extend(bullets([
    "<b>ssh-audit</b>: gi&agrave; incluso nella Kali di questo range; non richiede installazione n&eacute; "
    "configurazione aggiuntiva.",
    "<b>nikto</b>: scanner di configurazione web storico, gi&agrave; incluso in Kali, adatto a rilevare header di "
    "sicurezza mancanti senza bisogno di credenziali n&eacute; di alcuna exploitation.",
    '<b>gobuster</b>, gi&agrave; incluso in Kali come ssh-audit e nikto, con la wordlist di dirb gi&agrave; presente '
    'su Kali (<font face="Courier" size="10.5">/usr/share/wordlists/dirb/common.txt</font>): content discovery '
    'minimale, stessa filosofia &ldquo;tool reali, non inventati&rdquo; di tutto il resto del laboratorio.',
    '<b>Configure_Apache aggiornato</b> per abilitare mod_status su meridian-web01, lasciandolo senza restrizioni di '
    "accesso, e <b>Configure_OpenSSH_Server aggiornato</b> per garantire la presenza della chiave host ECDSA: le "
    "due sole modifiche infrastrutturali rispetto a Primo contatto.",
    "<b>Nessun nuovo tool o configurazione su router o ansible-control</b>: il lab resta deliberatamente minimale "
    "nelle modifiche infrastrutturali.",
]))

story.append(P("6. Playbook section", "H2c"))
story.append(P('Ruoli Ansible nuovi o modificati per questo lab (<font face="Courier" size="10.5">Configure_Apache'
               '</font> e <font face="Courier" size="10.5">Configure_OpenSSH_Server</font>). Tutti gli altri '
               '&mdash; <font face="Courier" size="10.5">Configure_Legacy_Apt_Source</font>, '
               '<font face="Courier" size="10.5">Install_Apache</font> (versione 2.4.18 dal menu), '
               '<font face="Courier" size="10.5">Install_OpenSSH_Server</font> (versione 7.2p2 dal menu), '
               '<font face="Courier" size="10.5">Configure_VyOS_Interfaces</font>, '
               '<font face="Courier" size="10.5">Configure_VyOS_Firewall</font>, '
               '<font face="Courier" size="10.5">Configure_NAT_Internet_Uplink</font>, '
               '<font face="Courier" size="10.5">Configure_ExploitDB</font> &mdash; restano invariati rispetto a '
               'Primo contatto: vedi quel documento per il dettaglio. Percorso dei playbook effettivi: '
               '<font face="Courier" size="10.5">catalogo/lab_CPPT/by-the-book/</font>.', "Bodyc"))

pb_rows = [
    head_row(["Componente", "Ruolo", "Tipo", "Cosa fa / installa"]),
    body_row(["meridian-web01", "Configure_Apache", "Configure",
              "Come in Primo contatto (pubblica il sito vetrina di Meridian: home con i prodotti, catalogo "
              "/prodotti/ con una scheda per prodotto, pagina /contatti/ e foglio di stile /stile.css), pi&ugrave; "
              "l&#39;abilitazione di mod_status (endpoint /server-status, parametro apache_server_status = all), "
              "lasciato senza restrizioni di accesso."]),
    body_row(["meridian-web01", "Configure_OpenSSH_Server", "Configure",
              "Garantisce la presenza della chiave host ECDSA (ecdsa-sha2-nistp256), necessaria per la flag 1; per "
              "il resto configurato come in Primo contatto."]),
    body_row(["attacker", "Configure_Dirb_Wordlists", "Configure",
              "Posiziona/aggiorna la wordlist di dirb (common.txt) usata da gobuster, gi&agrave; presente su Kali: "
              "ssh-audit, nikto e gobuster non vengono installati, sono gi&agrave; nella Kali del range."]),
]
story.append(make_table(pb_rows, [32 * mm, 40 * mm, 20 * mm, 78 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Verifica dello scope", "H3c"))
story.append(P("Stesso cliente e stesso blocco autorizzato (203.0.113.0/28) di &ldquo;Primo contatto&rdquo; &mdash; "
               "ma la verifica qui sotto &egrave; autosufficiente: non serve aver fatto quel lab per completare "
               "questo.", "Bodyc"))
story.extend(code_block([
    "$ nmap -sn 203.0.113.0/28",
    "",
    "$ nmap -sV -p- 203.0.113.10",
    "",
    "$ nmap -sV -p- 203.0.113.12",
]))
story.append(P('Risultato: due host vivi (203.0.113.10 e .12); solo .10 espone una porta 80 oltre alla 22 &mdash; '
               '&egrave; il web tier pubblico descritto nel mandato. .12 resta fuori scope e non va toccato oltre '
               'questa identificazione. Il target per tutti i controlli che seguono &egrave; quindi '
               '<font face="Courier" size="10.5">meridian-web01, 203.0.113.10</font>.', "Bodyc"))

story.append(P("2. Flag 1 &mdash; audit hardening SSH", "H3c"))
story.extend(code_block(["$ ssh-audit 203.0.113.10"]))
story.append(P('Tra gli algoritmi host-key segnalati <font face="Courier" size="10.5">[fail]</font>, '
               '<font face="Courier" size="10.5">ecdsa-sha2-nistp256</font> compare con la nota &ldquo;using '
               'elliptic curves that are suspected as being backdoored by the U.S. National Security Agency&rdquo; '
               '&rarr; <b>FLAG{ECDSA-SHA2-NISTP256}</b>.', "Bodyc"))

story.append(P("3. Flag 2 &mdash; cifratura in transito", "H3c"))
story.extend(code_block([
    "$ nmap -p 443 203.0.113.10",
    "443/tcp closed https",
    "",
    "$ curl -I http://203.0.113.10/",
    "HTTP/1.1 200 OK",
    "Date: Mon, 14 Dec 2026 15:17:42 GMT",
    "Server: Apache/2.4.18 (Ubuntu)",
    "Last-Modified: Mon, 14 Dec 2026 09:21:57 GMT",
    "ETag: \"70e-6629492c7ac77\"",
    "Accept-Ranges: bytes",
    "Content-Length: 1806",
    "Vary: Accept-Encoding",
    "Content-Type: text/html",
]))
story.append(P("Date cambia a ogni richiesta, Last-Modified ed ETag a ogni installazione del lab: i valori qui "
               "sopra vengono da una prova reale e sul proprio lab saranno diversi.", "Bodyc"))
story.append(P("Risultato: 443/tcp closed, nessun redirect verso HTTPS nella risposta sulla porta 80 &mdash; il "
               "sito gira interamente in chiaro, inclusi il sito vetrina di Meridian (prodotti, prezzi, dati di "
               "contatto) che viaggia tutto in chiaro sulla porta 80: un dettaglio che rafforza ulteriormente "
               "questo finding per un e-commerce. Per un retailer in ambito PCI DSS &egrave; un finding serio, non "
               "cosmetico &mdash; e l&#39;elenco completo degli header di risposta qui sopra torner&agrave; utile "
               "pi&ugrave; avanti, per la Flag 3 &rarr; <b>FLAG{NO-TLS}</b>.", "Bodyc"))

story.append(P("4. Flag 3 &mdash; audit header di sicurezza", "H3c"))
story.extend(code_block(["$ nikto -h 203.0.113.10"]))
story.extend(code_block([
    "+ [007342] /: X-Frame-Options header is deprecated and was replaced with the",
    "  Content-Security-Policy HTTP header with the frame-ancestors directive.",
]))
story.append(P('L&#39;avviso di nikto non dice pi&ugrave; &ldquo;X-Frame-Options missing&rdquo; come in versioni '
               'precedenti: segnala l&#39;header <font face="Courier" size="10.5">X-Frame-Options</font> come '
               'deprecato e consiglia di adottare in alternativa una '
               '<font face="Courier" size="10.5">Content-Security-Policy</font>. La CSP citata &egrave; il rimedio '
               'suggerito da nikto, non il nome del controllo che risulta assente &mdash; e l&#39;avviso da solo '
               'parla solo di deprecazione, non di assenza. La prova che l&#39;header sia davvero assente viene '
               'invece dalla risposta completa di curl -I vista al passo precedente (Flag 2): tra gli header '
               'elencati l&igrave; &mdash; Date, Server, Last-Modified, ETag, Accept-Ranges, Content-Length, Vary, '
               'Content-Type &mdash; <font face="Courier" size="10.5">X-Frame-Options</font> non compare. '
               'L&#39;header di cui si parla, e che qui manca davvero, resta '
               '<font face="Courier" size="10.5">X-Frame-Options</font> &mdash; nessuna protezione da clickjacking '
               '&rarr; <b>FLAG{X-FRAME-OPTIONS}</b>.', "Bodyc"))

story.append(P("5. Flag 4 &mdash; content discovery", "H3c"))
story.extend(code_block(["$ gobuster dir -u http://203.0.113.10 -w /usr/share/wordlists/dirb/common.txt"]))
story.extend(code_block([
    ".hta                 (Status: 403) [Size: 277]",
    ".htaccess            (Status: 403) [Size: 277]",
    ".htpasswd            (Status: 403) [Size: 277]",
    "index.html           (Status: 200) [Size: 1806]",
    "server-status        (Status: 200) [Size: 14864]",
]))
story.append(P('Le tre righe <font face="Courier" size="10.5">.ht*</font> con 403 sono il rumore di fondo normale '
               "di una wordlist generica (Apache nega sempre l&#39;accesso diretto a questi file) e aiutano a "
               'riconoscere che <font face="Courier" size="10.5">server-status</font> con 200 &egrave; l&#39;unico '
               'risultato davvero interessante; <font face="Courier" size="10.5">index.html</font> con 200 conferma '
               'solo la home gi&agrave; nota. Da notare anche cosa non compare: n&eacute; /prodotti/ n&eacute; '
               '/contatti/, perch&eacute; <font face="Courier" size="10.5">common.txt</font> &egrave; una wordlist '
               "di soli termini inglesi e non contiene quelle parole &mdash; lo stesso limite che il lab successivo "
               'risolve costruendo una wordlist su misura. Tra i path trovati, '
               '<font face="Courier" size="10.5">/server-status</font> risponde 200 ed espone connessioni e worker '
               "live di Apache &mdash; un endpoint diagnostico mai disabilitato dopo l&#39;installazione &rarr; "
               "<b>FLAG{SERVER-STATUS}</b>.", "Bodyc"))

story.append(P("6. Flag 5 &mdash; sintesi finale", "H3c"))
story.append(P('Dei quattro finding raccolti oggi, due rientrano chiaramente nella famiglia SI (System and '
               'Information Integrity) di NIST SP 800-53, perch&eacute; sono difetti di configurazione: '
               "l&#39;algoritmo SSH debole e l&#39;endpoint "
               '<font face="Courier" size="10.5">/server-status</font> esposto. L&#39;assenza di TLS, invece, '
               "riguarda la protezione dei dati in transito &mdash; famiglia SC (System and Communications "
               'Protection), non SI &rarr; <b>FLAG{SC}</b>. L&#39;header '
               '<font face="Courier" size="10.5">X-Frame-Options</font> assente (segnalato da nikto come '
               "deprecato) resta deliberatamente fuori da questa classificazione: non &egrave; un difetto di "
               "configurazione (SI) n&eacute; riguarda dati in transito (SC) &mdash; va segnalato come finding "
               "applicativo a s&eacute;, da classificare solo dopo un confronto con il compliance officer (vedi "
               "Report finale). Chi ha gi&agrave; completato &ldquo;Primo contatto&rdquo; pu&ograve; applicare la "
               "stessa lettura alle sue due CVE (entrambe SI) &mdash; ma la flag si risolve comunque senza quel "
               "lab.", "Bodyc"))

story.append(P("Verifica della risposta", "H3c"))
story.append(P("La domanda &egrave; volutamente aperta e <b>FLAG{SC}</b> &egrave; la risposta di riferimento, non "
               "l&#39;unica formulazione accettata. &Egrave; corretta qualunque risposta che soddisfi tutte e due "
               "queste condizioni:", "Bodyc"))
story.extend(bullets([
    "identifica la famiglia System and Communications Protection (SC) come quella a cui appartiene l&#39;assenza "
    "di TLS, motivandola con la protezione dei dati in transito;",
    "la distingue esplicitamente dalla famiglia System and Information Integrity (SI), dove restano invece "
    "l&#39;algoritmo SSH debole e l&#39;endpoint /server-status esposto.",
]))
story.append(P("Non conta la forma esatta della stringa: <b>FLAG{SYSTEM-AND-COMMUNICATIONS-PROTECTION}</b> scritta "
               "per esteso va accettata allo stesso modo di <b>FLAG{SC}</b>; rispondere SI (o il suo nome per "
               "esteso) &egrave; invece sbagliato qualunque sia la forma usata, perch&eacute; classifica "
               "l&#39;assenza di TLS nella famiglia sbagliata.", "Bodyc"))

story.append(P("7. Report finale", "H3c"))
story.append(P("Tabella finding &rarr; famiglia di controllo &rarr; severit&agrave; &rarr; raccomandazione, pronta "
               "per il compliance officer: l&#39;algoritmo SSH debole e l&#39;endpoint di default esposto restano "
               "priorit&agrave; di hardening sotto SI; l&#39;assenza di TLS (SC) &egrave; l&#39;unica voce fuori da "
               "quella famiglia; l&#39;header mancante resta un finding applicativo a s&eacute; da segnalare, senza "
               "forzarne la famiglia NIST senza prima verificarla con il compliance officer. Se hai gi&agrave; "
               "completato &ldquo;Primo contatto&rdquo;, le sue due CVE si inseriscono nello stesso report sotto SI "
               "&mdash; ma questo lab, da solo, produce gi&agrave; un report completo e coerente.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
