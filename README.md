# Garmin Dashboard

**Adresse:** https://garmin.robert-sang.workers.dev/ (Mobil: `/m/`)

Privates, täglich aktualisiertes Trainings- und Gesundheits-Dashboard als statische Website
(Deutsch, ohne Backend, ohne Framework, ohne Tracker).

- `/` – Desktop-Ansicht mit Details (Übersicht, Herz und Erholung, Schlaf, Training, Körper)
- `/m/` – iPhone-Ansicht (Heute, Herz, Schlaf, Training), installierbar als Web-App

Telefone (Breite unter 700 px oder iPhone) werden automatisch auf `/m/` geleitet. In beiden Ansichten
gibt es einen Umschalt-Link, die Wahl wird im Browser gespeichert.

## Wochenrückblick (Desktop)

Seite „Wochenrückblick“: Auswahl einer der letzten 12 vollständigen Wochen (Mo bis So) mit Kennzahlen im Vergleich zur Vorwoche, Highlights, Tagesdiagrammen und Tagestabelle. Mittelwerte nur über vorhandene Tage und Nächte.

## Seiten Laufen, Radfahren, Golf (Desktop)

- **Laufen:** Tempo, Herzfrequenz, Effizienz sowie Laufdynamik (Kadenz, Bodenkontaktzeit, vertikale Oszillation,
  vertikales Verhältnis, Schrittlänge, Leistung), soweit die Uhr sie aufzeichnet. Dazu Vergleich der letzten 90 Tage mit den 90 Tagen davor
  und regelbasierte Hinweise.
- **Radfahren:** Wochenkilometer, Tempo, Herzfrequenz, Effizienz. Garmin liefert hier keine Leistung oder Trittfrequenz.
- **Golf:** Runden (ab 2 Stunden oder 3 km; Aktivitäten über 10 Stunden werden ignoriert), Dauer, Strecke, Herzfrequenz, Plätze.
  Garmin liefert über diesen Zugang keine Scorekarten oder Schlagdaten, daher kein echtes Strokes Gained. Runden kannst du in
  `config/golf_runden.json` von Hand eintragen (Beispiel steht auf der Seite); sie werden mit Scratch-Richtwerten verglichen
  (Putts 29,9, GIR 59 %, Fairways 51 %, grobe Mittelwerte aus Arccos-Auswertungen von Golf Monthly).
- Neue Felder (Laufdynamik, Platzname) erscheinen nach einem Workflow-Lauf mit „Komplette Historie“.

## Supabase (zentrale Datenbank)

Der Workflow schreibt alle Garmin-Daten zusätzlich in deine Supabase-Datenbank (Schema `garmin`: `daily`, `sleep`, `hrv`,
`activities`, `weight`, `fitness_age`), damit andere Apps sie mitnutzen können. Täglich werden die letzten 30 Tage abgeglichen
(Upsert, mehrfaches Senden ist unschädlich); mit „Komplette Historie“ beim manuellen Start geht alles in einem Rutsch.
Zugriff wie bei Speed Lab und Fit Lab: kein Direktzugriff auf die Tabellen, nur über die Funktionen `garmin_ingest` (schreiben) und
`garmin_read` (lesen) mit langen geheimen Codes. Deren Hash liegt in der Datenbank, der Klartext nirgends im Repo.

Die Tabellen liegen im eigenen Schema `garmin`, getrennt von den Tabellen von Speed Lab und Fit Lab (`public.speedlab`, `public.fitlab`),
im selben Supabase-Projekt. Es gibt zwei Codes: einen **Schreibcode** (nur der GitHub-Workflow) und einen **Lesecode** (andere Apps, nur lesen).

Einrichtung:

1. [SQL-Editor deines Supabase-Projekts](https://supabase.com/dashboard/project/njipzdfnzpiremmbimty/sql/new) öffnen,
   den Inhalt von `supabase/garmin.sql` einfügen und ausführen.
2. Zwei eigene, lange Codes wählen (je mindestens 24 Zeichen) und im selben Editor ausführen:
   `insert into garmin.access(code_hash, can_write) values (encode(sha256(convert_to('DEIN-SCHREIBCODE', 'UTF8')), 'hex'), true);` und
   `insert into garmin.access(code_hash, can_write) values (encode(sha256(convert_to('DEIN-LESECODE', 'UTF8')), 'hex'), false);`
3. Im Repo unter [Actions-Secrets](https://github.com/Ro83r7/Garmin/settings/secrets/actions) drei Secrets anlegen:
   `SUPABASE_URL` (`https://njipzdfnzpiremmbimty.supabase.co`), `SUPABASE_KEY` (der Publishable Key aus Speed Lab, beginnt mit
   `sb_publishable_`) und `SUPABASE_GARMIN_CODE` (dein **Schreibcode**).
4. Workflow einmal mit der kompletten Historie starten: [Actions → Tägliches Update](https://github.com/Ro83r7/Garmin/actions/workflows/daily.yml),
   Knopf *Run workflow*, Branch `main`, Haken „Komplette Historie neu holen“ (sonst lässt Claude ihn für dich laufen).

### Daten in anderen Apps lesen

Mit dem **Lesecode** und dem Publishable Key (beide dürfen in der jeweiligen App liegen wie bei Speed Lab, der Lesecode gehört aber nicht ins Repo):

```js
const SB = 'https://njipzdfnzpiremmbimty.supabase.co', KEY = 'sb_publishable_…', READ_CODE = '…';
async function garmin(table, since) {   // table: daily | sleep | hrv | activities | weight | fitness_age
  const r = await fetch(SB + '/rest/v1/rpc/garmin_read', {
    method: 'POST', headers: { 'Content-Type': 'application/json', apikey: KEY },
    body: JSON.stringify({ p_code: READ_CODE, p_table: table, p_since: since || null })
  });
  if (!r.ok) throw new Error(r.status + ' ' + await r.text());
  return r.json();   // Array von Zeilen
}
// Beispiel: alle Läufe seit Januar
const laeufe = (await garmin('activities', '2026-01-01')).filter(a => a.type === 'running');
```

Im Supabase-Dashboard (Table Editor oder SQL-Editor) kannst du die Tabellen im Schema `garmin` jederzeit direkt abfragen.
Soll eine App auch schreiben, bekommt sie einen eigenen Schreibcode.

## Sicherheit und Robustheit

- **Strenge Sicherheits-Header** (`site/_headers`): Content-Security-Policy ohne fremde Quellen und ohne Inline-Skripte,
  kein Einbetten in fremde Seiten, HSTS, Permissions-Policy. Texte aus Garmin-Daten (Aktivitätstyp, Ort) werden vor der Anzeige
  maskiert.
- **Offline lesbar**: Ein Service Worker (`site/sw.js`) holt immer zuerst frische Daten und zeigt ohne Netz den zuletzt geladenen Stand.
  Weiterleitungen (etwa die Anmeldung über Cloudflare Access) werden nie zwischengespeichert.
- **Prüfung bei jedem Pull Request** (`.github/workflows/check.yml`): Python-Skripte, Build, JSON-Dateien, JavaScript-Syntax und ein Suchlauf
  nach versehentlich eingecheckten Schlüsseln. GitHub-Actions sind auf feste Versionen (Commit-SHA) gepinnt.
- **Supabase**: Falsche Zugangscodes werden pro Versuch 1 Sekunde gebremst.

## Zeitplan

Der Workflow läuft alle 30 Minuten in der Nacht und am Vormittag (UTC 22:00 bis 08:30, das sind im Winter 23:00 bis 09:30 und im
Sommer 00:00 bis 10:30 deutscher Zeit) und sonst alle 2 Stunden (UTC 09, 11, 13, 15, 17, 19 und 21 Uhr). GitHub startet Zeitpläne erfahrungsgemäß verspätet; viele Einträge
sorgen dafür, dass trotzdem kurz nach dem Aufstehen ein Lauf kommt. Ob die Uhrdaten schon bei Garmin liegen, hängt zusätzlich davon ab,
wann die Uhr mit dem Handy synchronisiert hat.

Die Website wird nur neu veröffentlicht, wenn sich Werte geändert haben oder der letzte Commit älter als 3 Stunden ist (dann wird der
„Stand“ aufgefrischt). Supabase wird bei jedem Lauf abgeglichen. Das Fitness-Alter holt der Abruf nur für die letzten 3 Tage, die komplette
Historie nur mit „Komplette Historie“. Alternative bei Bedarf: Auslöser über Cloudflare mit festen Uhrzeiten.

## Designs

Ganz unten auf jeder Seite steht klein „Design: Aurora · Sorbet · Rainbow · Hawaii · Klassisch“. Die Wahl wird im Browser gespeichert
(`localStorage`, gilt für Desktop und Mobil) und bleibt bis zur nächsten Umstellung. Standard ist Aurora.
Die Farben der Designs stehen in `site/assets/themes.css`, die Wahl in `site/assets/theme.js`.

## So funktioniert es

Für Laien erklärt, farbig auf 5 Seiten: [docs/Garmin-Dashboard-Architektur.pdf](docs/Garmin-Dashboard-Architektur.pdf) (neu erzeugen mit `python3 docs/build_architektur_pdf.py`).

```
GitHub Action (nachts, siehe Zeitplan unten)
  scripts/fetch_garmin.py  →  data/*.json        (Rohdaten, Upsert nach Datum)
  scripts/build.py         →  site/data/*.json   (Wochen, Mittel, Baselines, KPIs)
  Commit nach main (nur bei Änderung)
Cloudflare Pages veröffentlicht den Ordner site/ direkt aus dem Repo
```

- `fetch_garmin.py` nutzt nur die Python-Standardbibliothek. Erster Lauf: Historie ab `2026-01-01`
  (Aktivitäten ab `2025-01-01`, damit der Jahresvergleich ein Vorjahr hat). Danach werden täglich die
  letzten 14 Tage neu geholt.
- Fehlende Werte bleiben Lücken (`null`), nie `0`. Der heutige Teiltag fließt in keinen Mittelwert ein.
- Einstellungen: `config/settings.json` (HFmax, Intervall-Zielzone, Wochenziel Zone 4/5),
  Phasen in den Charts: `config/events.json`.
- Der „Stand“-Zeitpunkt ist der letzte erfolgreiche Abruf. Ist er älter als 36 Stunden, erscheint ein gelber Hinweis.
  Da sich dieser Zeitpunkt täglich ändert, entsteht jeden Tag ein Commit.

## Das musst du einmal selbst tun

1. **Pull Request mergen** ([Pull Requests](https://github.com/Ro83r7/Garmin/pulls)).
   Der Zeitplan der Action läuft nur auf dem Standardzweig (`main`).
2. **Secret prüfen oder anlegen:** [Actions-Secrets des Repos](https://github.com/Ro83r7/Garmin/settings/secrets/actions)
   → *New repository secret*, Name `GARMIN_PERSONAL_API_KEY`, Wert = dein Garmin-Personal-API-Key.
   Der Key gehört nie in Dateien, Commits oder Issues.
3. **Cloudflare mit dem Repo verbinden:** [Cloudflare Dashboard → Workers & Pages](https://dash.cloudflare.com/?to=/:account/workers-and-pages)
   → Create → Connect to Git → dieses Repo wählen, Production branch `main`.
   Die Datei `wrangler.jsonc` im Repo legt fest, dass der Ordner `site/` ausgeliefert wird.
   Einstellungen: *Root directory* `/`, *Build command* leer, *Deploy command* `npx wrangler deploy`.
   Der Projektname in Cloudflare muss dem `name` in `wrangler.jsonc` entsprechen (sonst dort anpassen).
   (Bei einem klassischen Pages-Projekt stattdessen *Build output directory* = `site`.)
   ([Anleitung](https://developers.cloudflare.com/workers/ci-cd/builds/))
4. **Zugriffsschutz aktivieren:** [Cloudflare Zero Trust](https://one.dash.cloudflare.com/) → Access → Applications →
   Self-hosted, die Pages-Domain eintragen, Richtlinie „Allow“ nur für deine E-Mail-Adresse (Einmal-PIN).
   ([Anleitung](https://developers.cloudflare.com/pages/configuration/preview-deployments/#customize-preview-deployments-access))
   Das Web-App-Manifest wird mit Anmeldedaten geladen (`crossorigin="use-credentials"`), damit die Installation hinter Access funktioniert.
5. **Workflow einmal manuell starten:** [Actions → Tägliches Update](https://github.com/Ro83r7/Garmin/actions/workflows/daily.yml)
   → *Run workflow* mit **Branch: main** (Haken „Komplette Historie“ nur, wenn du alles neu laden willst). Beim ersten Lauf werden die Beispieldaten verworfen und die echte Historie geladen.
6. Blockiert das Pushen der Action: [Workflow-Berechtigungen](https://github.com/Ro83r7/Garmin/settings/actions)
   (*Read and write permissions*) bzw. einen Branch-Schutz für `main` prüfen.

## Offene Punkte (später, keine Priorität)

- [ ] **Zugriffsschutz aktivieren**, solange fehlt, ist die Seite für jeden mit der Adresse erreichbar (nur `noindex`).
  Cloudflare → Workers & Pages → dein Projekt → *Settings* → *Domains & Routes* → *Cloudflare Access* aktivieren,
  Richtlinie „Allow“ nur für deine E-Mail-Adresse ([Anleitung](https://developers.cloudflare.com/cloudflare-one/applications/configure-apps/self-hosted-public-app/)).

### Optional: Deploy-Hook

Veröffentlicht Cloudflare nach dem Action-Commit nicht von selbst neu (normalerweise tut es das, weil der
Push ein Git-Ereignis ist), lege in Cloudflare Pages → Settings → Builds → *Deploy hooks* ([Doku](https://developers.cloudflare.com/pages/configuration/deploy-hooks/)) einen Hook an,
speichere die URL als Secret `CLOUDFLARE_DEPLOY_HOOK` und entferne die Kommentarzeichen beim letzten Schritt in
`.github/workflows/daily.yml`.

## Lokal ausprobieren

```bash
python3 scripts/make_sample_data.py   # 120 Tage Beispieldaten (Seite zeigt BEISPIELDATEN)
python3 scripts/build.py
python3 -m http.server 8000 --directory site
```

Dann `http://localhost:8000/` (Desktop) bzw. `/m/` öffnen. Echte Daten lokal holen:
`GARMIN_PERSONAL_API_KEY=… python3 scripts/fetch_garmin.py` (Key nur in der Shell setzen).

## Datenschutz

- `noindex` per Meta-Tag, `robots.txt` und `X-Robots-Tag` (`site/_headers`); das Repo bleibt privat.
- Keine CDN-Aufrufe zur Laufzeit, keine Tracker, keine Analytics. Icons sind als Inline-SVG eingebettet
  (Lucide, ISC-Lizenz, siehe `site/assets/ICONS-LICENSE.txt`).
- Auf jeder Seite steht der Hinweis „Keine medizinische Bewertung“. Ampeln vergleichen dich nur mit deiner
  eigenen Baseline (Ø der letzten 28 Tage), nie mit Normwerten.

## Berechnungen in Kürze

- **Veränderung:** letzter vollständiger Wert minus Mittel der 28 Tage davor (mindestens 7 Werte nötig).
- **Ampel:** Abweichung in Standardabweichungen der eigenen 28 Tage; grün „Im Rahmen/Besser“, gelb „Etwas schwächer“
  (ab 0,75 σ), rot „Deutlich schwächer“ (ab 1,5 σ). Immer mit Symbol und Text.
- **VO2max:** Garmin liefert sie über den Personal-API-Zugang nicht. Hauptwert nach Uth: 15,3 × HFmax ÷ Ruhepuls
  (Ruhepuls = Mittel der 28 Tage davor; passt zum Garmin-Wert in der App). Daneben steht klein die Differenz zu einem zweiten
  Verfahren: Median aus Tempo und Herzfrequenz deiner Läufe der letzten 180 Tage (ACSM-Laufformel, Anteil der
  Herzfrequenzreserve), mindestens 3 geeignete Läufe.
- **Longevity+:** Kalenderalter minus Fitness-Alter in Jahren (aus `chronologicalAge` und `fitnessAge` von Garmin).
  Positiv heißt: Das Fitness-Alter liegt unter dem Kalenderalter. Springt um +1, wenn Garmin dein Alter erhöht.
- **Intervall-Wochen:** Minuten in Zone 4 + 5 (`hrTimeInZone_4/5`) aller Aktivitäten, Woche Mo bis So.
- **Intensitätsminuten:** moderat + 2 × intensiv (wie bei Garmin), Woche Mo bis So.
