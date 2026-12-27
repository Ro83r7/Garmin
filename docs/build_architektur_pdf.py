#!/usr/bin/env python3
"""Erzeugt docs/Garmin-Dashboard-Architektur.pdf (5 Seiten A4, farbig).

Aufruf:  python3 docs/build_architektur_pdf.py
Braucht: Node.js mit Playwright/Chromium; Schriften kommen von Google Fonts
(ohne Netz fällt die Seite auf Inter bzw. Systemschriften zurück).
"""
import pathlib, subprocess, tempfile

OUT = pathlib.Path(__file__).resolve().parent
PDF = OUT / "Garmin-Dashboard-Architektur.pdf"

C = {
    "garmin": ("#1E7FD8", "#E6F1FC"),
    "github": ("#4B4FC4", "#ECECFB"),
    "cf": ("#EE7A1E", "#FDF0E4"),
    "web": ("#D23C88", "#FBE8F2"),
    "sb": ("#1C9E5E", "#E4F5EC"),
    "fit": ("#0E9C9C", "#E2F4F4"),
    "claude": ("#CF5A34", "#FAEAE3"),
    "ghost": ("#8A97A6", "#F2F4F6"),
}


def node(x, y, w, h, key, title, lines):
    col, tint = C[key]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{tint}" stroke="{col}" stroke-width="2.5"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="12" fill="{col}"/>',
           f'<rect x="{x}" y="{y+24}" width="{w}" height="16" fill="{col}"/>',
           f'<text x="{x+16}" y="{y+27}" class="nt">{title}</text>']
    ty = y + 66
    for kind, txt in lines:
        out.append(f'<text x="{x+16}" y="{ty}" class="{kind}">{txt}</text>')
        ty += 24
    return "\n".join(out)


def badge(x, y, n, key):
    col = C[key][0]
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="#fff" stroke="{col}" stroke-width="3"/>'
            f'<text x="{x}" y="{y+5.5}" class="bn" fill="{col}">{n}</text>')


def label(x, y, txt, key):
    col = C[key][0]
    w = len(txt) * 8.2 + 16
    return (f'<rect x="{x}" y="{y-16}" width="{w:.0f}" height="23" rx="11.5" fill="#fff" stroke="{col}" stroke-width="1.5"/>'
            f'<text x="{x+8}" y="{y}" class="lb" fill="{col}">{txt}</text>')


def arrow(d, key, dashed=False):
    col = C[key][0]
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3"{dash} marker-end="url(#m-{key})"/>'


markers = "".join(
    f'<marker id="m-{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
    f'<path d="M0 0L10 5L0 10z" fill="{v[0]}"/></marker>' for k, v in C.items())

svg = f"""<svg viewBox="0 0 760 1000" xmlns="http://www.w3.org/2000/svg">
<defs>{markers}</defs>
<rect x="30" y="190" width="700" height="330" rx="20" fill="#F7F7FE" stroke="{C['github'][0]}" stroke-width="2" stroke-dasharray="3 5"/>
<text x="54" y="226" class="ft" fill="{C['github'][0]}">GITHUB</text>

{arrow("M230 85 L286 85", "garmin")}
{arrow("M420 140 L420 241", "garmin")}
{arrow("M350 380 L326 380", "github")}
{arrow("M190 490 L190 586", "cf")}
{arrow("M190 710 L190 786", "web")}
{arrow("M525 490 L525 586", "sb")}
{arrow("M525 710 L525 786", "fit")}
{arrow("M630 140 L630 186", "claude", True)}
{arrow("M730 85 L748 85 L748 650 L705 650", "claude", True)}
{arrow("M748 650 L748 962 L12 962 L12 650 L56 650", "claude", True)}

{node(30, 30, 200, 110, "garmin", "Garmin-Uhr", [("ns", "misst Puls, Schlaf, Läufe")])}
{node(290, 30, 210, 110, "garmin", "Garmin Connect", [("ns", "Garmins Cloud"), ("nm", "Personal API")])}
{node(530, 30, 200, 110, "claude", "Claude Code", [("ns", "baut und wartet")])}
{node(60, 245, 262, 245, "github", "Repository", [("ns", "das Archiv"), ("nm", "Ro83r7/Garmin"), ("ns", "Programmcode"), ("ns", "Webseite site/"), ("ns", "Daten als JSON"), ("ns", "Änderungsgeschichte")])}
{node(350, 245, 350, 245, "github", "GitHub Actions", [("ns", "der Zeitplan-Roboter"), ("nm", "fetch_garmin.py  abholen"), ("nm", "build.py         rechnen"), ("nm", "sync_supabase.py spiegeln"), ("nm", "git commit       speichern"), ("ns", "alle 30 Min. bzw. 2 Std.")])}
{node(60, 590, 260, 120, "cf", "Cloudflare", [("ns", "Worker liefert die Seite"), ("nm", "garmin.…workers.dev")])}
{node(350, 590, 350, 120, "sb", "Supabase", [("ns", "Datenbank in Paris"), ("nm", "garmin_ingest · garmin_read")])}
{node(60, 790, 260, 110, "web", "Webapp", [("ns", "Browser  /"), ("ns", "iPhone   /m/")])}
{node(350, 790, 350, 110, "fit", "Fit Lab · Speed Lab", [("ns", "eigene Trainings-Apps"), ("ns", "lesen die Garmin-Werte")])}

{badge(258, 62, 1, "garmin")}
{badge(420, 172, 2, "garmin")}
{badge(338, 345, 3, "github")}
{badge(190, 540, 4, "cf")}
{badge(190, 748, 5, "web")}
{badge(525, 540, 6, "sb")}
{badge(525, 748, 7, "fit")}

{label(436, 236, "Abruf mit Schlüssel", "garmin")}
{label(206, 560, "neuer Stand", "cf")}
{label(206, 760, "Seite laden", "web")}
{label(541, 560, "mit Schreibcode", "sb")}
{label(541, 760, "mit Lesecode", "fit")}
{label(500, 175, "Code & PRs", "claude")}
{label(268, 968, "Wartung über MCP", "claude")}
</svg>"""

steps = [
    ("garmin", "Uhr → Garmin", "Die Uhr überträgt ihre Messungen per Bluetooth an die Garmin-Connect-App. Die lädt sie in Garmins Cloud hoch."),
    ("garmin", "Abholen", "Ein Zeitplan bei GitHub startet ein kleines Programm. Es meldet sich mit einem geheimen Schlüssel bei Garmin an und lädt die neuen Werte."),
    ("github", "Rechnen und ablegen", "Ein zweites Programm rechnet Mittelwerte, Wochen, VO2max und Tipps aus und legt alles als Datendateien im Archiv ab."),
    ("cf", "Veröffentlichen", "Cloudflare bemerkt den neuen Stand im Archiv und verteilt die Seite innerhalb von Sekunden auf seine Server."),
    ("web", "Anschauen", "Browser oder iPhone holen die Seite bei Cloudflare ab und zeichnen daraus die Kurven."),
    ("sb", "Kopie für andere Apps", "Parallel schreibt GitHub dieselben Daten in die Supabase-Datenbank, abgesichert durch einen Schreibcode."),
    ("fit", "Weiternutzen", "Fit Lab und Speed Lab lesen die Werte mit einem eigenen Lesecode, etwa für die Trainingssteuerung."),
]

cards = [
    ("garmin", "Datenquelle", "Garmin-Uhr und Garmin Connect",
     "Die Uhr misst rund um die Uhr Ruhepuls, Schlaf, Herzfrequenzvariabilität (HRV), Schritte und jede Aktivität. Garmin Connect ist Garmins Cloud, in der diese Werte landen.",
     "Die <b>Personal API</b> ist eine offizielle Datenschnittstelle. Mit einem persönlichen Schlüssel lassen sich die eigenen Daten abfragen: Tageswerte, Schlaf, HRV, Fitnessalter, Gewicht, Aktivitäten.",
     "Immer wenn die Uhr mit dem Handy synchronisiert."),
    ("github", "Motor", "GitHub Actions",
     "Ein Rechner bei GitHub, der nach Zeitplan von selbst anspringt. Er arbeitet vier Schritte ab: Daten bei Garmin abholen, Kennzahlen berechnen, eine Kopie an Supabase schicken, das Ergebnis im Archiv speichern.",
     "Python-Skripte wie <code>fetch_garmin.py</code> und <code>build.py</code>. Der Garmin-Schlüssel liegt verschlüsselt als „Secret“ bei GitHub und steht in keiner Datei.",
     "Zwischen etwa 23 und 10 Uhr alle 30 Minuten, danach ungefähr alle 2 Stunden. GitHub startet geplante Läufe oft verspätet, deshalb so dicht."),
    ("github", "Gedächtnis", "GitHub-Repository",
     "Das Archiv des Projekts. Hier liegen der Programmcode, die fertige Webseite im Ordner <code>site/</code> und die berechneten Daten als JSON-Dateien. Jede Änderung ist mit Zeitstempel festgehalten.",
     "Git, das Versionsverwaltungssystem. Neue Daten werden nur gespeichert, wenn sich etwas geändert hat oder der letzte Stand älter als 3 Stunden ist.",
     "Nach jedem Lauf der Actions und wenn Claude neuen Code einbringt."),
    ("cf", "Schaufenster", "Cloudflare Worker",
     "Cloudflare betreibt Server auf der ganzen Welt. Der Worker <code>garmin</code> nimmt den Ordner <code>site/</code> aus dem Archiv und liefert ihn unter der eigenen Adresse aus, schnell und verschlüsselt.",
     "Eine kurze Einstellungsdatei (<code>wrangler.jsonc</code>) und Sicherheitsregeln (<code>_headers</code>). Sie verbieten z. B. fremde Skripte und das Einbetten der Seite in andere Seiten.",
     "Automatisch bei jedem neuen Stand im Archiv, meist binnen einer Minute."),
    ("web", "Oberfläche", "Die Webapp",
     "Das eigentliche Dashboard. Am Rechner gibt es Übersicht, Woche, Herz, Schlaf, Training, Laufen, Rad, Golf und Körper. Das iPhone bekommt unter <code>/m/</code> eine kompakte Ansicht mit vier Reitern.",
     "Reines HTML und JavaScript ohne fremde Bibliotheken; die Diagramme zeichnet die Seite selbst. Ein kleiner Hintergrunddienst hält die letzte Version vor, damit sie auch offline aufgeht.",
     "Beim Öffnen. Ist der Stand älter als 36 Stunden, erscheint ein gelber Hinweis."),
    ("sb", "Datendrehscheibe", "Supabase",
     "Eine Datenbank in der Cloud (Rechenzentrum Paris). Sie hält eine Kopie aller Garmin-Werte, damit andere eigene Apps sie nutzen können, ohne selbst mit Garmin zu sprechen.",
     "Zwei Türen statt freiem Zugang: <code>garmin_ingest</code> nimmt Daten nur mit Schreibcode an, <code>garmin_read</code> gibt sie nur mit Lesecode heraus. Gespeichert sind nur Prüfsummen der Codes; Fehlversuche werden um eine Sekunde gebremst.",
     "Bei jedem Lauf der Actions, direkt nach dem Abholen."),
    ("fit", "Abnehmer", "Fit Lab und Speed Lab",
     "Zwei eigene Trainings-Apps im selben Supabase-Projekt. Sie lesen die Garmin-Werte, etwa Ruhepuls oder HRV, und nutzen sie für ihre eigenen Auswertungen.",
     "Mit dem Lesecode über <code>garmin_read</code>. Schreiben können sie in die Garmin-Tabellen nicht.",
     "Wenn sie geöffnet werden."),
    ("claude", "Baumeister", "Claude Code",
     "Der KI-Assistent hat das Projekt gebaut: Skripte, Seite, Designs, Datenbank-Regeln. Er arbeitet auf Zuruf und ist am täglichen Datenfluss nicht beteiligt. Das Dashboard läuft auch ohne ihn weiter.",
     "Änderungen gehen als Vorschlag (Pull Request) ins Archiv und werden erst nach Freigabe übernommen. Über MCP-Zugänge prüft und wartet Claude Supabase und Cloudflare.",
     "Nur wenn jemand eine Aufgabe gibt."),
]


def card(c):
    key, role, title, what, how, when = c
    col, tint = C[key]
    return f"""<article class="card" style="--c:{col};--t:{tint}">
  <div class="side"><span class="role">{role}</span><h3>{title}</h3></div>
  <div class="body"><p>{what}</p>
    <dl><dt>Womit</dt><dd>{how}</dd><dt>Wann</dt><dd>{when}</dd></dl></div>
</article>"""


ghost = f"""<article class="card ghost" style="--c:{C['ghost'][0]};--t:{C['ghost'][1]}">
  <div class="side"><span class="role">Nicht im Einsatz</span><h3>GitHub Pages</h3></div>
  <div class="body"><p>GitHubs eigener Webseiten-Dienst wäre eine Alternative zum Ausliefern gewesen. Das Projekt nutzt dafür Cloudflare, weil dort eigene Sicherheitsregeln und später ein Zugangsschutz möglich sind.</p></div>
</article>"""

rainbow = "".join(f'<span style="background:{C[k][0]}"></span>' for k in ["garmin", "github", "cf", "web", "sb", "fit", "claude"])


def foot(n):
    return f'<footer><div class="rb">{rainbow}</div><span>Garmin-Dashboard · Architektur</span><span>Seite {n} von 5</span></footer>'


step_html = "".join(
    f'<li style="--c:{C[k][0]};--t:{C[k][1]}"><span class="no">{i}</span><div><b>{t}</b><p>{d}</p></div></li>'
    for i, (k, t, d) in enumerate(steps, 1))

html = f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Garmin-Dashboard Architektur</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@500;700&display=swap">
<style>
@page{{size:A4;margin:0}}
:root{{--ink:#18233A;--muted:#55607A;--d:"Bricolage Grotesque","Inter",sans-serif;--b:"Source Sans 3","Inter",sans-serif;--m:"JetBrains Mono","DejaVu Sans Mono",monospace}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:var(--b);color:var(--ink);font-size:10.6pt;line-height:1.45;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:210mm;height:297mm;padding:15mm 15mm 0;position:relative;overflow:hidden;break-after:page;background:#fff;display:flex;flex-direction:column;gap:6mm}}
.page:last-child{{break-after:auto}}
h1,h2,h3{{font-family:var(--d);margin:0;line-height:1.1}}
h2{{font-size:21pt;font-weight:800}}
.kicker{{font-family:var(--m);font-size:8pt;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}}
p{{margin:0}}
code{{font-family:var(--m);font-size:.82em;background:rgba(24,35,58,.07);padding:0 4px;border-radius:3px}}
footer{{position:absolute;left:15mm;right:15mm;bottom:9mm;display:flex;justify-content:space-between;align-items:center;font-size:8pt;color:var(--muted);gap:6mm}}
footer .rb{{display:flex;height:5px;flex:1;border-radius:3px;overflow:hidden;order:1}}
footer .rb span{{flex:1}}
footer span:last-child{{order:2}}

.cover{{padding:0;gap:0}}
.hero{{position:relative;height:118mm;padding:20mm 15mm 0;color:#fff;overflow:hidden;
  background:linear-gradient(125deg,#1E7FD8 0%,#4B4FC4 32%,#D23C88 62%,#EE7A1E 100%)}}
.hero .blob{{position:absolute;border-radius:50%;opacity:.35}}
.hero h1{{font-size:38pt;font-weight:800;letter-spacing:-.01em;max-width:150mm;position:relative}}
.hero .sub{{font-size:13pt;max-width:140mm;margin-top:6mm;opacity:.95;position:relative}}
.hero .kicker{{color:rgba(255,255,255,.85);margin-bottom:5mm;display:block;position:relative}}
.chips{{display:flex;flex-wrap:wrap;gap:2.5mm;margin-top:8mm;position:relative}}
.chips span{{background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.5);border-radius:20px;padding:1.2mm 3.5mm;font-size:9pt;font-weight:600}}
.cover .inner{{padding:9mm 15mm 0;display:flex;flex-direction:column;gap:5mm}}
.steps{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:3.2mm}}
.steps li{{display:flex;gap:3mm;align-items:flex-start;background:var(--t);border-radius:10px;padding:3mm 3.5mm}}
.steps li:last-child{{grid-column:1/-1}}
.steps .no{{flex:none;width:9mm;height:9mm;border-radius:50%;background:var(--c);color:#fff;font-family:var(--m);font-weight:700;display:grid;place-items:center;font-size:11pt}}
.steps b{{font-family:var(--d);font-size:11.5pt;color:var(--c)}}
.steps p{{font-size:9.8pt;margin-top:.5mm}}

.diagram{{flex:1;display:flex;flex-direction:column;align-items:center;gap:4mm}}
.diagram svg{{width:162mm;height:auto}}
.nt{{fill:#fff;font-family:var(--d);font-weight:800;font-size:19px}}
.ns{{fill:#2B3550;font-family:var(--b);font-size:16px}}
.nm{{fill:#2B3550;font-family:var(--m);font-size:13.5px;white-space:pre}}
.bn{{font-family:var(--m);font-weight:700;font-size:15px;text-anchor:middle}}
.lb{{font-family:var(--b);font-weight:700;font-size:13.5px}}
.ft{{font-family:var(--d);font-weight:800;font-size:17px;letter-spacing:.1em}}
.legend{{display:flex;gap:8mm;font-size:9pt;color:var(--muted);flex-wrap:wrap;justify-content:center}}
.legend i{{display:inline-block;width:12mm;height:0;border-top:3px solid #1E7FD8;vertical-align:middle;margin-right:2mm}}
.legend i.d{{border-top:3px dashed #CF5A34}}

.cards{{display:flex;flex-direction:column;gap:4.2mm}}
.card{{display:grid;grid-template-columns:46mm 1fr;border-radius:12px;overflow:hidden;background:var(--t);break-inside:avoid}}
.card .side{{background:var(--c);color:#fff;padding:4.5mm 4.5mm;display:flex;flex-direction:column;gap:2mm}}
.card .role{{font-family:var(--m);font-size:7.6pt;letter-spacing:.1em;text-transform:uppercase;opacity:.9}}
.card h3{{font-size:14pt;font-weight:800}}
.card .body{{padding:4mm 5mm;display:flex;flex-direction:column;gap:2.2mm;font-size:9.9pt}}
.card dl{{margin:0;display:grid;grid-template-columns:13mm 1fr;gap:1.2mm 3mm}}
.card dt{{font-weight:700;color:var(--c)}}
.card dd{{margin:0}}
.card.ghost{{background:#fff;border:2px dashed var(--c)}}
.intro{{color:var(--muted);max-width:165mm}}

.two{{display:grid;grid-template-columns:1fr 1fr;gap:6mm}}
.panel{{border-radius:14px;padding:6mm;display:flex;flex-direction:column;gap:3mm}}
.panel h3{{font-size:15pt}}
.panel ul{{margin:0;padding-left:4.5mm;display:flex;flex-direction:column;gap:2mm}}
.gl{{display:grid;grid-template-columns:auto 1fr;gap:2.2mm 4mm;margin:0}}
.gl dt{{font-family:var(--m);font-weight:700;font-size:9.5pt}}
.gl dd{{margin:0}}
.facts{{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm}}
.fact{{border-radius:12px;padding:4mm;color:#fff;display:flex;flex-direction:column;gap:1mm}}
.fact b{{font-family:var(--d);font-size:20pt;line-height:1}}
.fact span{{font-size:9pt;opacity:.95}}
.note{{border-left:4px solid #D23C88;background:#FBE8F2;border-radius:0 10px 10px 0;padding:4mm 5mm;font-size:10pt}}
</style></head><body>

<section class="page cover">
  <div class="hero">
    <div class="blob" style="width:90mm;height:90mm;right:-20mm;top:-25mm;background:#EE7A1E"></div>
    <div class="blob" style="width:60mm;height:60mm;right:35mm;bottom:-28mm;background:#1C9E5E"></div>
    <span class="kicker">Architektur · für Neugierige ohne IT-Hintergrund</span>
    <h1>So kommt der Puls von der Uhr aufs Handy</h1>
    <p class="sub">Ein Messwert der Garmin-Uhr durchläuft mehrere Stationen, bevor er im Dashboard als Kurve erscheint. Dieses Heft zeigt, wer mit wem spricht und was jeder Baustein tut.</p>
    <div class="chips"><span>Garmin</span><span>GitHub</span><span>Cloudflare</span><span>Webapp</span><span>Supabase</span><span>Fit Lab</span><span>Claude</span></div>
  </div>
  <div class="inner">
    <div><span class="kicker">Der Weg eines Messwerts</span><h2 style="margin-top:1.5mm">Sieben Schritte, alle automatisch</h2></div>
    <ol class="steps">{step_html}</ol>
  </div>
  {foot(1)}
</section>

<section class="page">
  <div><span class="kicker">Das Gesamtbild</span><h2 style="margin-top:1.5mm">Wer spricht mit wem?</h2></div>
  <div class="diagram">
    {svg}
    <div class="legend"><span><i></i>täglicher Datenfluss, automatisch (Nummern = Reihenfolge)</span><span><i class="d"></i>Bauen und Warten durch Claude, nur bei Bedarf</span></div>
  </div>
  {foot(2)}
</section>

<section class="page">
  <div><span class="kicker">Die Bausteine im Einzelnen · Teil 1</span><h2 style="margin-top:1.5mm">Von der Uhr bis ins Schaufenster</h2></div>
  <p class="intro">Jeder Steckbrief beantwortet drei Fragen: Was macht der Baustein, womit macht er es, und wann passiert es.</p>
  <div class="cards">{''.join(card(c) for c in cards[:4])}</div>
  {foot(3)}
</section>

<section class="page">
  <div><span class="kicker">Die Bausteine im Einzelnen · Teil 2</span><h2 style="margin-top:1.5mm">Anzeigen, teilen, weiterbauen</h2></div>
  <div class="cards">{''.join(card(c) for c in cards[4:])}{ghost}</div>
  {foot(4)}
</section>

<section class="page">
  <div><span class="kicker">Zum Schluss</span><h2 style="margin-top:1.5mm">Auf einen Blick</h2></div>
  <div class="facts">
    <div class="fact" style="background:#1E7FD8"><b>30 Min.</b><span>Abruf-Takt nachts und morgens</span></div>
    <div class="fact" style="background:#4B4FC4"><b>0</b><span>Handgriffe im Alltag</span></div>
    <div class="fact" style="background:#EE7A1E"><b>2</b><span>Ansichten: Rechner und iPhone</span></div>
    <div class="fact" style="background:#1C9E5E"><b>2</b><span>Codes: einer zum Schreiben, einer zum Lesen</span></div>
  </div>
  <div class="two">
    <div class="panel" style="background:#E4F5EC"><h3 style="color:#1C9E5E">Was geschützt ist</h3>
      <ul>
        <li>Der Garmin-Schlüssel liegt nur verschlüsselt bei GitHub und taucht in keiner Datei auf.</li>
        <li>Supabase lässt niemanden direkt an die Tabellen, nur durch zwei Türen mit Code.</li>
        <li>Die Webseite lädt nichts von fremden Servern und lässt sich nicht in andere Seiten einbetten.</li>
        <li>Suchmaschinen werden gebeten, nichts zu indexieren.</li>
        <li>Jeder Code-Vorschlag durchläuft einen automatischen Test, der auch nach versehentlich enthaltenen Geheimnissen sucht.</li>
      </ul></div>
    <div class="panel" style="background:#ECECFB"><h3 style="color:#4B4FC4">Kleines Glossar</h3>
      <dl class="gl">
        <dt>API</dt><dd>Schnittstelle, über die Programme Daten austauschen.</dd>
        <dt>Repository</dt><dd>Projektarchiv mit vollständiger Änderungsgeschichte.</dd>
        <dt>Commit</dt><dd>Ein gespeicherter Zwischenstand im Archiv.</dd>
        <dt>Pull Request</dt><dd>Ein Änderungsvorschlag, der vor der Übernahme geprüft wird.</dd>
        <dt>Worker</dt><dd>Kleines Programm auf Cloudflares Servern.</dd>
        <dt>JSON</dt><dd>Einfaches Textformat für Daten.</dd>
        <dt>MCP</dt><dd>Standard, über den Claude Werkzeuge anderer Dienste bedienen darf.</dd>
      </dl></div>
  </div>
  <div class="note"><b>Wichtig:</b> Das Dashboard zeigt Messwerte und Schätzungen wie VO2max oder Fitnessalter. Es ist keine medizinische Bewertung.</div>
  <p style="font-size:9pt;color:var(--muted)">Stand November 2026.</p>
  {foot(5)}
</section>
</body></html>"""

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + process.argv[2], { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: process.argv[3], format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
"""

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    (t / "print.html").write_text(html, encoding="utf-8")
    (t / "render.js").write_text(JS)
    subprocess.run(["node", str(t / "render.js"), str(t / "print.html"), str(PDF)], check=True)
print(f"geschrieben: {PDF}")
