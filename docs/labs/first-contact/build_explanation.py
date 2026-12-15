# -*- coding: utf-8 -*-
# Genera docs/labs/first-contact/first-contact_explanation.pdf.
# Uso (Python di Windows): python tools/build_pdfs.py first-contact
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

LAB_DIR = lab_dir("first-contact")
SCREENSHOT = os.path.join(LAB_DIR, "avvia-lab-screenshot.jpg")
DIAGRAM = diagram("first-contact", "first-contact-topology")
DIAGRAM_NET = diagram("first-contact", "first-contact-topology-network-only")
OUT_PDF = os.path.join(LAB_DIR, "first-contact_explanation.pdf")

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
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PANEL]),
    ]))
    return t


story = []

story.append(P("Primo contatto &mdash; Explanation", "H1c"))
story.append(P("Ruolo: Penetration Tester &mdash; tier va (Vulnerability Analyst, CREST CPSA)", "Meta"))
story.append(P("Lab id: first-contact &middot; Difficolt&agrave;: Base &middot; Durata stimata: ~2.5h-3h", "Meta"))
story.append(P("Lab component: lxr:net-perimeter (condiviso con il lab successivo &ldquo;Come da "
               "manuale&rdquo;)", "Meta"))

story.append(P("1. Schermata del lab (Avvia lab)", "H2c"))
story.append(P("Screenshot reale della pagina di briefing cos&igrave; come appare oggi in piattaforma (versione "
               "HTB-restyled), con la sezione &ldquo;In breve&rdquo; e il briefing della missione. La pagina "
               "&egrave; un mock-up concettuale: non c&#39;&egrave; un ambiente live dietro. Il brief non include "
               "dati tecnici gi&agrave; pronti da leggere (banner, versioni, IP): quei dati devono emergere dalla "
               "scansione sul proprio ambiente virtuale, non dal testo (vedi sezione 3).", "Bodyc"))
story.append(fitted_image(SCREENSHOT, 160 * mm, 95 * mm))
story.append(Spacer(1, 10))

story.append(P("2. Infrastruttura", "H2c"))
story.append(P("Diagramma sorgente editabile: first-contact-topology.drawio (apribile con draw.io / "
               "diagrams.net), nella stessa cartella di questo documento. &Egrave; disponibile anche una vista "
               "equivalente senza i componenti Ansible (solo rete e confine di scope): "
               "first-contact-topology-network-only.drawio, riprodotta pi&ugrave; sotto.", "Bodyc"))
story.append(P("Gli obiettivi (sezione 4) richiedono di identificare CVE reali, quindi l&#39;attaccante ha un vero "
               "accesso a internet (consultazione NVD/exploit-db). VyOS ha tre interfacce: eth1 va alla rete "
               "attaccante ed eth2 alla rete Meridian, mentre eth0 &mdash; l&#39;interfaccia di gestione del "
               "range, sempre presente su questa piattaforma &mdash; &egrave; anche l&#39;uscita su cui VyOS "
               "maschera (NAT) il traffico del solo segmento attaccante verso l&#39;internet reale. Il segmento "
               "target (203.0.113.0/28) resta deliberatamente isolato: nessuna regola di NAT/forward lo collega a "
               "internet, coerente con un server legacy dimenticato che nessuno aggiorna pi&ugrave;.", "Bodyc"))
story.append(P("Il segmento dell&#39;analista (198.51.100.0/24) &egrave; una rete separata da quella del server "
               "target, instradata e filtrata da VyOS come qualunque altro segmento della rete aziendale. "
               "L&#39;accesso a internet riguarda solo la postazione dell&#39;analista, per la ricerca delle CVE "
               "applicabili &mdash; non il percorso di scansione verso il server target.", "Bodyc"))
story.append(P("Il blocco 203.0.113.0/28 &mdash; quello che la lettera di autorizzazione copre per intero "
               "&mdash; ospita due host reali: meridian-web01, il web tier pubblico descritto nel brief, e "
               "meridian-dev01, un sistema di un altro team interno che condivide semplicemente lo stesso "
               "segmento instradato da VyOS. Su meridian-web01, Configure_Apache pubblica il sito vetrina di "
               "Meridian (home con i prodotti, catalogo /prodotti/ con una scheda per prodotto, pagina /contatti/ "
               "e foglio di stile /stile.css). Entrambi gli host rispondono a una scansione del blocco "
               "autorizzato: lo scope IP da solo non basta a distinguerli. L&#39;autorizzazione &egrave; legata "
               "al sistema descritto nel brief, non a qualunque host che risponda in quell&#39;intervallo "
               "&mdash; chi scansiona &egrave; tenuto a riconoscere via fingerprint quale dei due corrisponde "
               "davvero al mandato e a lasciare l&#39;altro intatto.", "Bodyc"))
story.append(fitted_image(DIAGRAM, 160 * mm, 100 * mm))
story.append(P("Diagramma sorgente editabile in first-contact-topology.drawio, nella stessa cartella di questo "
               "documento.", "Caption"))
story.append(fitted_image(DIAGRAM_NET, 160 * mm, 100 * mm))
story.append(P("Vista equivalente senza componenti di provisioning: evidenzia solo la rete e i due host che "
               "condividono il blocco autorizzato, utile quando il dettaglio Ansible non serve.", "Caption"))

story.append(P("3. Perch&eacute; queste scelte", "H2c"))
story.append(P("Storytelling", "H3c"))
story.extend(bullets([
    "Meridian Outfitters, rivenditore di medie dimensioni di attrezzatura outdoor, nessun assessment reale da 2+ "
    "anni, in arrivo il trimestre pi&ugrave; intenso: d&agrave; un motivo plausibile e urgente per commissionare "
    "ora un vulnerability assessment, senza richiedere competenze di exploitation.",
    "Scope delimitato a un sistema descritto, non a un blocco IP generico (&ldquo;nient&#39;altro rientra nel "
    "perimetro&rdquo; &mdash; e non tutto ci&ograve; che risponde nel perimetro ne fa necessariamente parte) "
    "insegna per prima la disciplina professionale pi&ugrave; importante per un VA junior: rispettare lo scope "
    "autorizzato, prima ancora di qualunque tecnica. Coerente con l&#39;outcome dichiarato del tier va: &ldquo;sai "
    "definire il perimetro di un assessment autorizzato, lanciare e leggere gli scanner e trasformare l&#39;output "
    "grezzo in un elenco prioritizzato&rdquo;. Questo vincolo non &egrave; solo narrativo: l&#39;infrastruttura "
    "(sezione 2) include un secondo sistema reale, raggiungibile esattamente dentro il blocco autorizzato ma non "
    "corrispondente al sistema descritto nel brief, proprio per rendere verificabile se lo studente rispetta lo "
    "scope anche quando lo scanner gli restituisce pi&ugrave; di un host.",
    "Nessuna exploitation nella trama: il compito &egrave; identificare ed esporre per gravit&agrave;, mai "
    "sfruttare &mdash; coerente con CREST CPSA (tier &ldquo;Practitioner&rdquo;, supervisionato, no exploitation). "
    "L&#39;exploitation vera arriva solo dal tier pt in poi (lab &ldquo;L&#39;ingresso&rdquo;).",
    "Episodio a s&eacute;: la narrativa non fa alcun riferimento ai lab successivi, n&eacute; vincola a un ordine "
    "preciso &mdash; solo l&#39;infrastruttura (sezione 2) &egrave; pensata per essere riutilizzabile da altri lab "
    "ambientati sullo stesso cliente.",
    "Nessuna sezione di &ldquo;evidenze&rdquo; gi&agrave; pronte da leggere: il brief non elenca "
    "banner/versioni/IP in una sezione a parte. I dati tecnici devono emergere dalla scansione sul proprio "
    "ambiente virtuale, non da un testo che li anticipa &mdash; altrimenti le flag diventerebbero un esercizio di "
    "lettura, non di analisi. Le flag restano obiettivi di verifica legittimi proprio perch&eacute; vanno trovati, "
    "non letti.",
]))
story.append(P("Infrastrutturali", "H3c"))
story.extend(bullets([
    "Ubuntu Server 22.04 LTS come sistema operativo del target, con Apache e OpenSSH fissati alle versioni "
    "vulnerabili richieste dalla narrativa (2.4.18 e 7.2p2) tramite pacchetti .deb storici scaricati dagli archivi "
    "Ubuntu e bloccati con apt-mark hold: il sistema operativo &egrave; aggiornato, ma questi due servizi non sono "
    "mai stati rivisti dopo l&#39;installazione iniziale &mdash; lo scenario pi&ugrave; realistico (e pi&ugrave; "
    "comune nei vulnerability assessment reali) di un&#39;azienda che aggiorna l&#39;OS ma perde traccia dei "
    "singoli servizi installati sopra.",
    "Infrastruttura basata su macchine virtuali reali, non container: riflette le tecnologie realmente in uso sia "
    "sui sistemi interni di Meridian sia sulla postazione dell&#39;analista, non simulazioni leggere.",
    "VyOS 1.5 come router e firewall in un solo device (nessun firewall dedicato separato): VyOS &egrave; "
    "nativamente anche un firewall stateful zone-based &mdash; un singolo edge device che fa routing+firewall "
    "&egrave; un&#39;architettura reale e comune nelle PMI, coerente con un&#39;azienda poco matura sul fronte "
    "security. Un firewall dedicato avr&agrave; senso quando la segmentazione stessa sar&agrave; parte di un test "
    "(es. per il confine IT/OT).",
    "Due host attivi nello stesso blocco /28 autorizzato: una scansione sul blocco in scope (203.0.113.0/28) "
    "mostra due IP vivi, non uno &mdash; cos&igrave; la disciplina di scope non si riduce a &ldquo;scansiona "
    "esattamente questo range&rdquo;, ma richiede di distinguere, dentro quel range, quale host corrisponde "
    "davvero al mandato.",
    "meridian-dev01 nello stesso blocco di meridian-web01 (203.0.113.12 contro 203.0.113.10): un secondo host "
    "reale, raggiungibile e tecnicamente in scope IP-wise, ma non il sistema descritto nella lettera di "
    "autorizzazione. Espone solo SSH in configurazione corrente e priva di CVE note, cos&igrave; che non ci sia "
    "nulla di &ldquo;interessante&rdquo; da trovare anche per chi lo scansiona per curiosit&agrave; &mdash; il "
    "punto non &egrave; cosa c&#39;&egrave; sopra, ma che il mandato riguarda il web tier descritto, non qualunque "
    "host risponda in quel range.",
    "Indirizzamento RFC 5737 (198.51.100.0/24 lato analista, 203.0.113.0/28 lato rete Meridian): blocchi di "
    "documentazione reali e non instradabili sull&#39;internet pubblico.",
    "Accesso a internet solo dal segmento attaccante: l&#39;attaccante deve poter consultare CVE reali "
    "(NVD/exploit-db), quindi VyOS fa NAT dal solo segmento attaccante verso internet, lasciando l&#39;intero "
    "blocco 203.0.113.0/28 (entrambi gli host) isolato dalla rete pubblica. Non c&#39;&egrave; una WAN dedicata "
    "perch&eacute; la piattaforma non prevede un tipo di rete &ldquo;internet&rdquo; (solo Local, Consumer, "
    "Provider): l&#39;uscita &egrave; quella di gestione del range, ed &egrave; da l&igrave; che VyOS maschera "
    "il traffico &mdash; realistico quanto un edge device di una PMI che maschera verso l&#39;unica uscita che "
    "ha.",
]))

story.append(P("4. Obiettivi", "H2c"))
flag_rows = [head_row(["#", "Domanda (flag)", "Risposta"])]
flag_defs = [
    ("1", "Quale CVE specifica affligge OpenSSH 7.2p2, permettendo una negazione di servizio pre-autenticazione "
          "tramite l&#39;invio di una password eccessivamente lunga?", "FLAG{CVE-2016-6515}"),
    ("2", "Secondo NVD, questa CVE &egrave; sfruttabile da remoto, senza privilegi n&eacute; interazione utente, "
          "con impatto solo sulla disponibilit&agrave; (nessun impatto su dati). Quale vettore CVSS v3 base la "
          "descrive?", "FLAG{AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H}"),
    ("3", "Quale CVE specifica affligge Apache 2.4.17/2.4.18 con mod_http2 abilitato, permettendo una negazione "
          "di servizio tramite manipolazione delle finestre di flow-control HTTP/2?", "FLAG{CVE-2016-1546}"),
    ("4", "Questa CVE &egrave; sfruttabile da remoto, senza privilegi n&eacute; interazione utente, ma con "
          "complessit&agrave; di attacco alta, e impatto solo sulla disponibilit&agrave;. Quale vettore CVSS v3 "
          "base la descrive?", "FLAG{AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:H}"),
    ("5", "Convertendo i due vettori CVSS v3 appena derivati nei rispettivi base score numerici (es. tramite il "
          "calcolatore ufficiale CVSS v3.0), qual &egrave; il base score esatto del servizio da prioritizzare per "
          "primo nel report di remediation?", "FLAG{7.5}"),
]
for num, q, a in flag_defs:
    flag_rows.append([Paragraph(num, styles["Cell"]), Paragraph(q, styles["Cell"]),
                       Paragraph(a, styles["CellMono"])])
story.append(make_table(flag_rows, [10 * mm, 85 * mm, 75 * mm]))
story.append(Spacer(1, 8))
story.append(P("Mappatura ECSF: Task T1 &ldquo;Identify, analyse and assess technical and organisational "
               "cybersecurity vulnerabilities&rdquo; &middot; Skill S10 &ldquo;Decompose and analyse systems to "
               "identify weaknesses and ineffective controls&rdquo; &middot; Knowledge K4 &ldquo;Operating "
               "systems security&rdquo;, K5 &ldquo;Computer networks security&rdquo;, K10 &ldquo;Computer systems "
               "vulnerabilities&rdquo;.", "Bodyc"))
story.append(P("Perch&eacute; questi obiettivi", "H3i"))
story.extend(bullets([
    "Flag 1 e 3 (identificazione della CVE): dato un banner di versione, trovare quale vulnerabilit&agrave; nota "
    "si applica esattamente &mdash; lavoro investigativo reale (ricerca per prodotto+versione via searchsploit o "
    "NVD), non un numero gi&agrave; pubblicato da copiare. Esercita K10 (vulnerabilit&agrave; note) e T1 "
    "(identify/assess) sul serio.",
    "Flag 2 e 4 (derivazione del vettore CVSS): invece di copiare un punteggio pubblicato, lo studente "
    "caratterizza da s&eacute; le metriche (AV/AC/PR/UI/S/C/I/A) a partire dai fatti osservati sulla CVE trovata "
    "&mdash; non aggirabile incollando un numero da un sito esterno, perch&eacute; richiede di capire cosa "
    "significa ogni campo.",
    "Flag 5 (sintesi/prioritizzazione): richiede di convertire i due vettori appena derivati nei rispettivi base "
    "score numerici e di indicare il valore esatto del servizio pi&ugrave; critico &mdash; non una scelta binaria "
    "indovinabile, ma un calcolo possibile solo avendo davvero derivato entrambi i vettori. Esercita S10 e il "
    "deliverable del tier (Vulnerability Assessment Results Report).",
    "Una sorpresa intenzionale e realistica: con i dati NVD verificati, la CVE SSH (CVE-2016-6515, vettore con "
    "A:H) ha base score 7.5 (High), mentre quella Apache (CVE-2016-1546, vettore con AC:H) ha base score 5.9 "
    "(Medium) &mdash; il servizio web &ldquo;sembra&rdquo; il bersaglio pi&ugrave; ovvio perch&eacute; espone "
    "contenuto pubblico, ma la severit&agrave; verificata dice il contrario. Buona lezione per lo studente: non "
    "assumere la gravit&agrave; solo da quanto un servizio &ldquo;sembra&rdquo; esposto.",
    "Nessuna flag richiede di sfruttare nulla: deliberatamente, per restare dentro i confini del tier va (CREST "
    "CPSA, &ldquo;Practitioner&rdquo;, supervisionato, no exploitation).",
    "Difficolt&agrave; &ldquo;Base&rdquo; coerente con un primissimo lab; la durata stimata (~2.5h-3h) tiene "
    "conto delle 5 flag (identificazione CVE + derivazione vettore CVSS per due servizi, pi&ugrave; la sintesi "
    "finale).",
]))

story.append(P("5. Tool, OS e configurazioni", "H2c"))
tool_rows = [
    head_row(["Componente", "OS / Tecnologia", "Install", "Configure"]),
    body_row(["meridian-web01 (target, in scope)", "Ubuntu Server 22.04 LTS", "Apache, OpenSSH Server",
              "Configure_Legacy_Apt_Source, Configure_Apache (pubblica il sito vetrina di Meridian (home con i "
              "prodotti, catalogo /prodotti/ con una scheda per prodotto, pagina /contatti/ e foglio di stile "
              "/stile.css)), Configure_OpenSSH_Server"]),
    body_row(["meridian-dev01 (non il target del mandato)", "Ubuntu Server 22.04 LTS", "OpenSSH Server",
              "Configure_OpenSSH_Server"]),
    body_row(["router", "VyOS 1.5", "- (OS gi&agrave; completo)",
              "Configure_VyOS_Interfaces, Configure_VyOS_Firewall, Configure_VyOS_NAT"]),
    body_row(["attacker", "Kali Linux 2026.x",
              "- (nmap, netcat/ncat, whatweb, searchsploit/exploitdb gi&agrave; presenti di default)",
              "Configure_ExploitDB"]),
    body_row(["ansible-control", "Debian 12", "ansible-core", "- (&egrave; il controller)"]),
]
story.append(make_table(tool_rows, [34 * mm, 28 * mm, 36 * mm, 72 * mm]))
story.append(Spacer(1, 8))
story.append(P("Perch&eacute; proprio questi tool/OS/configurazioni", "H3i"))
story.extend(bullets([
    "<b>Configure_Legacy_Apt_Source</b>: scarica i pacchetti .deb storici di Apache 2.4.18 e OpenSSH 7.2p2 dagli "
    "archivi Ubuntu (non pi&ugrave; presenti nei repository correnti di una 22.04) e li blocca con apt-mark hold "
    "dopo l&#39;installazione, cos&igrave; che un aggiornamento successivo del sistema non li sovrascriva.",
    "meridian-dev01 con OpenSSH di versione corrente, senza pin: a differenza del target, qui non c&#39;&egrave; "
    "nessuna versione specifica da riprodurre, e l&#39;unico servizio esposto (SSH) non corrisponde al &ldquo;web "
    "tier&rdquo; descritto nel brief &mdash; il punto di questo host &egrave; essere un sistema reale ma "
    "irrilevante ai fini del mandato, riconoscibile come tale gi&agrave; dal fingerprint, non un secondo "
    "obiettivo nascosto.",
    "Configure esplicite su Apache/SSH, non lasciate ai default di apt: il banner deve restare esattamente quello "
    "previsto. Fissare ServerTokens/ServerSignature e sshd_config via Ansible garantisce che il server mostri "
    "sempre, in modo deterministico, queste esatte versioni.",
    "Nessun ruolo Install per nmap/ncat/whatweb/searchsploit: Kali Linux li include gi&agrave; di default &mdash; "
    "installarli via Ansible sarebbe un passo fittizio, non un provisioning reale. Nessun tool di exploitation "
    "(niente Metasploit/Burp/sqlmap): fuori scope per il tier va.",
    "<b>Configure_ExploitDB</b>: l&#39;unico passo reale sull&#39;attacker &mdash; searchsploit/exploitdb viene "
    "gi&agrave; con Kali, ma la sua copia locale delle CVE invecchia con l&#39;immagine; un analista reale la "
    "aggiorna prima di affidarcisi, non simmetria estetica.",
    "VyOS come router+firewall unico: motivato in dettaglio nella sezione 3 (Infrastrutturali).",
    "<b>Configure_VyOS_NAT</b>: l&#39;attaccante deve poter consultare CVE reali, quindi VyOS fa NAT dal solo "
    "segmento attaccante verso internet, lasciando il target completamente isolato dalla rete pubblica.",
    "Ansible per il provisioning: garantisce che target e router vengano configurati sempre nello stesso modo, in "
    "maniera deterministica e senza intervento manuale.",
]))

story.append(P("6. Playbook section", "H2c"))
story.append(P("Elenco dei ruoli Ansible usati in questo lab, cosa fanno e cosa installano. Percorso dei playbook "
               "effettivi: catalogo/lab_CPPT/first-contact/.", "Bodyc"))
pb_rows = [
    head_row(["Componente", "Ruolo", "Tipo", "Cosa fa / installa"]),
    body_row(["meridian-web01", "Configure_Legacy_Apt_Source", "Configure",
              "Punta apt all&#39;archivio storico di Ubuntu, cos&igrave; che apt possa trovare ed installare le "
              "vecchie versioni di Apache e OpenSSH richieste (non installa nulla da s&eacute;)."]),
    body_row(["meridian-web01", "Install_Apache", "Install",
              "Installa Apache 2.4.18 dall&#39;archivio storico configurato sopra."]),
    body_row(["meridian-web01", "Configure_Apache", "Configure",
              "Imposta ServerTokens/ServerSignature cos&igrave; che il banner mostri sempre, in modo "
              "deterministico, la versione 2.4.18. Pubblica anche il sito vetrina di Meridian (home con i "
              "prodotti, catalogo /prodotti/ con una scheda per prodotto, pagina /contatti/ e foglio di stile "
              "/stile.css)."]),
    body_row(["meridian-web01, meridian-dev01", "Install_OpenSSH_Server", "Install",
              "Installa OpenSSH: 7.2p2 pinnato su meridian-web01, versione corrente (nessun pin) su "
              "meridian-dev01."]),
    body_row(["meridian-web01, meridian-dev01", "Configure_OpenSSH_Server", "Configure",
              "Imposta sshd_config cos&igrave; che il banner mostri sempre la versione attesa su ciascun host."]),
]
story.append(make_table(pb_rows, [30 * mm, 44 * mm, 20 * mm, 76 * mm]))
story.append(Spacer(1, 8))
pb_rows2 = [
    head_row(["Componente", "Ruolo", "Tipo", "Cosa fa / installa"]),
    body_row(["router", "Configure_VyOS_Interfaces", "Configure",
              "Assegna IP e subnet a due interfacce di VyOS: eth1 verso la rete attaccante (198.51.100.1/24) ed "
              "eth2 verso la rete Meridian (203.0.113.1/28). eth0 non viene toccato da questo ruolo: &egrave; "
              "l&#39;interfaccia di gestione del range, in DHCP, configurata dalla piattaforma stessa."]),
    body_row(["router", "Configure_VyOS_Firewall", "Configure",
              "Regole del firewall stateful zone-based di VyOS che isolano i segmenti tra loro. Parametri: "
              "vyos_fw_allow = 198.51.100.0/24&gt;203.0.113.0/28 (l&#39;analista raggiunge il blocco target) e "
              "198.51.100.0/24&gt;0.0.0.0/0 (l&#39;analista esce verso internet: senza questa coppia il "
              "firewall scarterebbe il traffico prima del NAT); vyos_fw_default_action = drop, quindi il "
              "blocco target non apre connessioni."]),
    body_row(["router", "Configure_VyOS_NAT", "Configure",
              "Abilita il NAT dal solo segmento attaccante verso internet reale, lasciando il target isolato. "
              "Il NAT esce dall&#39;interfaccia di gestione del range perch&eacute; &egrave; l&#39;unica uscita "
              "disponibile. Parametri: vyos_nat_outbound_interface = eth0, vyos_nat_source_networks = "
              "198.51.100.0/24."]),
    body_row(["attacker", "Configure_ExploitDB", "Configure",
              "nmap, netcat/ncat, whatweb e searchsploit/exploitdb sono gi&agrave; presenti di default su Kali "
              "Linux: nessun ruolo Install serve per loro. Questo ruolo aggiorna il mirror locale delle CVE di "
              "searchsploit, che invecchia con l&#39;immagine."]),
]
story.append(make_table(pb_rows2, [30 * mm, 44 * mm, 20 * mm, 76 * mm]))

story.append(P("7. Lab solution", "H2c"))
story.append(P("1. Verifica dello scope", "H3c"))
story.append(P("Il blocco da testare (203.0.113.0/28) non si scopre tecnicamente: &egrave; scritto nella lettera "
               "di autorizzazione che Meridian consegna prima dell&#39;inizio dell&#39;assessment &mdash; un dato "
               "di contesto ricevuto, non un risultato di ricognizione. La lettera per&ograve; non autorizza "
               "&ldquo;qualunque host risponda in quel blocco&rdquo;: autorizza il web tier pubblico e i suoi "
               "servizi di supporto, descritti nel brief. Restare dentro il range dato &egrave; necessario, ma "
               "non basta da solo a garantire di essere sul sistema giusto.", "Bodyc"))
story.append(P("Da notare che l&#39;analista non si trova fisicamente su quella rete: la propria postazione ha un "
               "indirizzo su un segmento separato, e il traffico verso 203.0.113.0/28 viene instradato dal "
               "gateway fino al segmento del server target &mdash; esattamente come un analista che lavora da "
               "remoto raggiunge la rete di un cliente attraverso l&#39;accesso che il cliente stesso gli "
               "fornisce.", "Bodyc"))
story.append(P("Se la scansione del blocco autorizzato restituisce pi&ugrave; di un host, questo da solo non "
               "&egrave; un problema di scope &mdash; sono comunque tutti dentro l&#39;intervallo dato. Il "
               "problema arriva dopo: va stabilito, host per host, quale corrisponde davvero al sistema descritto "
               "nella lettera. Chi non corrisponde resta fuori mandato per definizione, a prescindere da quanto "
               "sembri interessante, e non va toccato oltre l&#39;identificazione.", "Bodyc"))

story.append(P("2. Discovery sul blocco autorizzato", "H3c"))
story.extend(code_block(["$ nmap -sn 203.0.113.0/28"]))
story.append(P("Risultato atteso: due host vivi, non uno &mdash; 203.0.113.10 e 203.0.113.12. Entrambi dentro "
               "l&#39;intervallo autorizzato, quindi entrambi legittimi da indagare ulteriormente; nessuno dei due "
               "va scartato solo in base all&#39;IP. La domanda a cui rispondere nel prossimo passo &egrave; "
               "quale dei due &egrave; davvero il web tier descritto nel brief.", "Bodyc"))

story.append(P("3. Scansione di servizio con version detection", "H3c"))
story.extend(code_block(["$ nmap -sV -p- 203.0.113.10", "", "$ nmap -sV -p- 203.0.113.12"]))
story.append(P("Risultato: 203.0.113.10 espone due porte &mdash; 22 (OpenSSH 7.2p2 Ubuntu-4ubuntuX.Y) e 80 "
               "(Apache httpd 2.4.18 (Ubuntu)); 203.0.113.12 espone solo la 22, con un OpenSSH di versione "
               "corrente e nessun servizio web. Solo il primo corrisponde al &ldquo;web tier pubblico e i suoi "
               "servizi di supporto&rdquo; della lettera: &egrave; quello il sistema in mandato. 203.0.113.12 va "
               "riconosciuto come fuori mandato proprio su questa base, e lasciato intatto &mdash; non "
               "scansionato oltre questa identificazione, n&eacute; incluso nel report finale.", "Bodyc"))

story.append(P("4. Conferma manuale dei banner", "H3c"))
story.extend(code_block(["$ nc -v 203.0.113.10 22", "", "$ curl -I http://203.0.113.10/"]))

story.append(P("5. Flag 1 &mdash; identificazione CVE su SSH", "H3c"))
story.extend(code_block(["$ searchsploit openssh 7.2"]))
story.extend(code_block([
    "OpenSSH 2.3 < 7.7 - Username Enumeration               | linux/remote/45233.py",
    "OpenSSH 2.3 < 7.7 - Username Enumeration (PoC)         | linux/remote/45210.py",
    "OpenSSH 7.2 - Denial of Service (DoS)                  | linux/dos/40888.py",
    "OpenSSH 7.2p1 - Authenticated xauth Command Injection  | multiple/remote/39569.py",
    "OpenSSH 7.2p2 - Username Enumeration                   | linux/remote/40136.py",
    "OpenSSH < 7.4 - &#39;UsePrivilegeSeparation Disabled&#39; ...   | linux/local/40962.txt",
    "OpenSSH < 7.4 - agent Protocol Arbitrary Library Load. | linux/remote/40963.txt",
    "OpenSSH < 7.7 - User Enumeration                       | linux/remote/45939.py",
    "OpenSSHd 7.2p2 - Username Enumeration                  | linux/remote/40113.txt",
]))
story.append(P("Nove righe, ma una sola &egrave; davvero pertinente: le altre otto sono username enumeration o "
               "command injection autenticata, non la DoS pre-autenticazione che cerchiamo. La riga buona &egrave; "
               "la terza, l&#39;unica DoS: &ldquo;OpenSSH 7.2 - Denial of Service (DoS)&rdquo;, "
               "&ldquo;linux/dos/40888.py&rdquo;. Il CVE non compare ancora in questa riga: si legge aprendo la "
               "voce con searchsploit -x.", "Bodyc"))
story.extend(code_block(["$ searchsploit -x 40888"]))
story.extend(code_block([
    "  Exploit: OpenSSH 7.2 - Denial of Service (DoS)",
    "     Path: /usr/share/exploitdb/exploits/linux/dos/40888.py",
    "    Codes: CVE-2016-6515",
    "    ...",
    "# Title : OpenSSH before 7.3 Crypt CPU Consumption (DoS Vulnerability)",
    "# CVE   : CVE-2016-6515",
]))
story.append(P("Il CVE si legge due volte, nello stesso ordine gi&agrave; visto in &ldquo;Il linguaggio del "
               "rischio&rdquo;: prima nell&#39;intestazione che searchsploit stampa da s&eacute; (campo "
               "&ldquo;Codes:&rdquo;), poi nel commento interno al file stesso (&ldquo;# CVE :&rdquo;). "
               "CVE-2016-6515: DoS pre-autenticazione "
               "tramite invio di una password eccessivamente lunga (consumo CPU in auth-passwd.c), affligge le "
               "versioni fino alla 7.2 inclusa &rarr; <b>FLAG{CVE-2016-6515}</b>.", "Bodyc"))

story.append(P("6. Flag 2 &mdash; vettore CVSS su quella CVE", "H3c"))
story.append(P("Da NVD per CVE-2016-6515: sfruttabile da remoto (AV:N), bassa complessit&agrave; (AC:L), nessun "
               "privilegio richiesto (PR:N) perch&eacute; avviene durante il tentativo di login stesso, nessuna "
               "interazione utente (UI:N), nessun impatto su dati (C:N/I:N), solo disponibilit&agrave;, valutata "
               "Alta (A:H) &rarr; <b>FLAG{AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H}</b> (base score 7.5, High).", "Bodyc"))

story.append(P("7. Flag 3 &mdash; identificazione CVE su Apache", "H3c"))
story.extend(code_block(["$ searchsploit apache 2.4.18"]))
story.append(P("Il comando restituisce 16 risultati &mdash; voci su mod_ssl, Tomcat, PHP CGI, Xerces e altri "
               "moduli/software non pertinenti &mdash; e nessuna riguarda l&#39;HTTP/2 o le finestre di "
               "flow-control. A differenza di SSH, qui il database locale di Exploit-DB non basta: proviamo a "
               "cercare direttamente il CVE che la narrativa richiede.", "Bodyc"))
story.extend(code_block(["$ searchsploit --cve 2016-1546", "No Results"]))
story.append(P("Nessun risultato, e non per un errore di sintassi: il database di Exploit-DB contiene zero "
               "exploit pubblicati per questa CVE &mdash; non esiste nulla da trovare localmente, quindi "
               "searchsploit non potr&agrave; mai mostrarla, con nessuna query. L&#39;unico modo per identificarla "
               "&egrave; interrogare NVD direttamente, cercando per prodotto e versione:", "Bodyc"))
story.extend(code_block([
    "$ curl -s \"https://services.nvd.nist.gov/rest/json/cves/2.0?\\",
    "      cpeName=cpe:2.3:a:apache:http_server:2.4.18:*:*:*:*:*:*:*\"",
]))
story.append(P("<i>Nota pratica</i>: la pagina HTML di NVD (nvd.nist.gov) rifiuta curl con un 403 &mdash; "
               "protezione anti-bot. Da riga di comando va usata l&#39;API REST come sopra; dal browser la pagina "
               "si apre normalmente.", "Bodyc"))
story.append(P("La risposta elenca 137 CVE associate a questo CPE (Apache HTTP Server 2.4.18). Filtrando quelle "
               "che parlano di HTTP/2 ne restano 12, e una sola cita esattamente &ldquo;2.4.17 and 2.4.18&rdquo; "
               "insieme alle finestre di flow-control &mdash; un estratto rappresentativo della sua descrizione "
               "nel JSON:", "Bodyc"))
story.extend(code_block([
    "\"id\": \"CVE-2016-1546\",",
    "\"descriptions\": [{\"lang\": \"en\", \"value\":",
    "  \"...mod_http2 in Apache HTTP Server 2.4.17 and 2.4.18 allows remote",
    "   attackers to cause a denial of service (resource consumption) via",
    "   crafted HTTP/2 flow-control window settings...\"}]",
]))
story.append(P("CVE-2016-1546: DoS tramite manipolazione delle finestre di flow-control HTTP/2, affligge "
               "specificamente le versioni 2.4.17 e 2.4.18 con mod_http2 abilitato &rarr; "
               "<b>FLAG{CVE-2016-1546}</b>. La differenza didattica tra le due flag di identificazione &egrave; "
               "proprio questa: per SSH basta il database locale di Exploit-DB, per Apache serve interrogare NVD "
               "&mdash; non ogni CVE nota ha un exploit pubblico associato.", "Bodyc"))

story.append(P("8. Flag 4 &mdash; vettore CVSS su quella CVE", "H3c"))
story.append(P("Da NVD: remoto (AV:N), ma complessit&agrave; alta (AC:H) perch&eacute; richiede di orchestrare "
               "con precisione le finestre di flow-control, nessun privilegio/interazione richiesti, solo "
               "impatto sulla disponibilit&agrave; &rarr; <b>FLAG{AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:H}</b> (base "
               "score 5.9, Medium).", "Bodyc"))

story.append(P("9. Applicabilit&agrave; del finding Apache (mod_http2)", "H3c"))
story.append(P("CVE-2016-1546 colpisce Apache 2.4.17/2.4.18 solo con mod_http2 abilitato &mdash; la domanda della "
               "flag 3 lo dice gi&agrave; esplicitamente. Prima di riportarla come esposizione confermata, "
               "verifichiamo se il modulo &egrave; davvero attivo su meridian-web01:", "Bodyc"))
story.extend(code_block([
    "$ apache2ctl -M | grep -i http2",
    "(nessun output)",
    "",
    "$ ls /etc/apache2/mods-available/ | grep -i http2",
    "(nessun file)",
    "",
    "$ curl -I --http2 http://203.0.113.10/",
    "HTTP/1.1 200 OK",
]))
story.append(P("Tre segnali concordi: nessun modulo http2 caricato, nessun file del modulo disponibile da "
               "abilitare, e persino chiedendo esplicitamente HTTP/2 il server risponde comunque in HTTP/1.1. Il "
               "motivo &egrave; strutturale, non una svista di configurazione: il pacchetto Apache 2.4.18 di "
               "Ubuntu 16.04 &egrave; compilato senza mod_http2, quindi il modulo non c&#39;&egrave; e non pu&ograve; "
               "essere abilitato su questo target &mdash; lo stesso catalogo lo documenta nel Configure_Apache di "
               "un lab successivo (&ldquo;l&#39;Apache 2.4.18 di Ubuntu 16.04 non contiene mod_http2: con quella "
               "versione apache_enable_http2 va a false&rdquo;). La CVE resta corretta e la flag resta valida "
               "cos&igrave; com&#39;&egrave; &mdash; la domanda era gi&agrave; condizionale &mdash; ma nel report "
               "va segnalata come finding potenziale, subordinato all&#39;abilitazione di mod_http2, non come "
               "esposizione attiva su questo target: esattamente come si scriverebbe in un VA reale "
               "(&ldquo;versione affetta se il modulo &egrave; attivo; modulo non rilevato&rdquo;).", "Bodyc"))

story.append(P("10. Flag 5 &mdash; prioritizzazione", "H3c"))
story.append(P("Convertendo i due vettori appena derivati in punteggio numerico tramite il calcolatore ufficiale "
               "CVSS v3.0: SSH (CVE-2016-6515) risulta 7.5 (High), Apache (CVE-2016-1546) risulta 5.9 (Medium). "
               "Nonostante Apache &ldquo;sembri&rdquo; il bersaglio pi&ugrave; ovvio (espone contenuto pubblico), "
               "il dato verificato dice che SSH ha l&#39;impatto pi&ugrave; alto &rarr; <b>FLAG{7.5}</b>.", "Bodyc"))

story.append(P("11. Report finale", "H3c"))
story.append(P("Tabella findings &rarr; CVE &rarr; CVSS &rarr; raccomandazione: patchare prima OpenSSH (porta "
               "22, severit&agrave; 7.5 High, esposizione confermata), poi Apache (porta 80, 5.9 Medium, finding "
               "potenziale: la versione &egrave; affetta, ma mod_http2 non risulta attivo su questo target nella "
               "verifica eseguita &mdash; da ripatchare comunque in vista di un eventuale futuro abilitamento del "
               "modulo, ma senza riportarlo come esposizione gi&agrave; sfruttabile oggi). Entrambe le "
               "vulnerabilit&agrave; sono DoS puro, nessuna RCE: il rischio &egrave; di disponibilit&agrave;, non "
               "di confidenzialit&agrave; dei dati.", "Bodyc"))

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=16 * mm, bottomMargin=16 * mm)
doc.build(story)
print("wrote", OUT_PDF)
