---
titel: "Grundsatz: SEO, Meta und Schema ohne SEO-Plugin – auf Basis von Meta Box und Bricks"
stand: 10.12.2026
version: 1.0
gilt_fuer: "alle WordPress-Projekte mit Bricks + Meta Box (Referenz: digizt-haushaltsgeraete.de)"
autor: Claude, für Nils Rudolph
---

# Grundsatz: SEO, Meta und Schema ohne SEO-Plugin

**Kurz:** Daten liegen in **Meta Box**, das Sichtbare baut **Bricks**, und den unsichtbaren Teil
(`<head>`-Tags, JSON-LD, Sitemap-Regeln, Weiterleitungen, IndexNow) liefert **ein kleines,
versioniertes Site-Plugin „SEO-Kern“**, das nur liest und nie selbst Inhalte hält. Rank Math, Yoast & Co.
fallen weg. Alles, was Redaktion oder Kunde pflegen, ist ein Meta-Box-Feld oder eine Bricks-Einstellung.

Dieses Dokument ist der Grundsatz für alle künftigen Projekte. DIGIZT Haushaltsgeräte dient als
durchgehendes Referenzbeispiel (Kästen „Referenz DIGIZT“), weil dort jedes Problem schon einmal
aufgetreten ist.

## Inhalt
1. Warum ohne SEO-Plugin
2. Architektur: wer macht was
3. Feldmodell in Meta Box
4. Title, Description, Canonical, Robots, Open Graph
5. Sitemap und robots.txt
6. Breadcrumbs
7. Schema/JSON-LD: Graph, `@id`-Muster, Typen je Seitentyp
8. Umsetzung in Bricks (Templates, dynamische Daten, Komponenten)
9. IndexNow
10. Weiterleitungen und 404
11. Der SEO-Kern: Aufbau, Code-Budget, Regeln
12. Migration weg von Rank Math (Ablauf, Feld-Mapping)
13. Pflege, Prüfung, Monitoring
14. Redaktionelle Regeln, die immer gelten
15. Offene Entscheidungen
- Anhang A: Beispiel-Graph einer Standortseite
- Anhang B: Prüfliste je Seitentyp
- Anhang C: Referenz DIGIZT auf einen Blick

---

## 1. Warum ohne SEO-Plugin

Was wir bei DIGIZT mit Rank Math Pro erlebt haben, gilt für jedes große SEO-Plugin:

| Problem | Beleg DIGIZT |
|---|---|
| **Logik verteilt auf Plugin-Masken, Vorlagen und Filter.** Niemand sieht im Ganzen, woher ein Schema-Knoten kommt. | Stadt-LocalBusiness aus einer Rank-Math-Vorlage, `@id` und `parentOrganization` aus `dz-seo.php`, Service aus drei weiteren Snippets, FAQPage aus einem vierten. Das Handover an DA-SEO brauchte 50 KB, um es zu erklären. |
| **Filter gegen das Plugin statt mit den Daten.** Jede Korrektur ist ein Workaround. | Grundgraph fehlte auf Geräte-/Marken-/Hubseiten (Schema-Typ „Keiner“), per Filter nachgerüstet; Breadcrumb-Eintrag `/reparatur/` per Filter entfernt; Archiv per Filter aus der Sitemap. |
| **Nicht behebbare Fehler.** | „&amp;“ in `articleSection`, weil Rank Math die Ausgabe durch `wp_kses_post_deep()` schickt. |
| **Seiteneffekte bei Skript-Änderungen.** | IndexNow meldet nur beim Speichern eines Beitrags; Sitemap-Cache aktualisiert sich bei neuen Seiten erst, wenn man die Sitemap-Einstellungen speichert. |
| **Doppelte Ausgaben.** | Article zweimal je Ratgeber (Standard + Vorlage); Gefahr doppelter FAQPage bei jedem Umbau. |
| **Gewicht und Updates.** | Großes Plugin mit Analytics, 404-Monitor, llms.txt, Bild-SEO usw., von dem wir einen Bruchteil brauchen; jedes Update muss über Staging. |

Was ein SEO-Plugin an Wert liefert, ist im Kern **wenig**: ein paar Felder, ein Dutzend `<head>`-Zeilen,
ein JSON-LD-Graph, eine Sitemap, Weiterleitungen. Felder kann Meta Box besser (mit Validierung, Zeichenzähler,
Admin-Spalten), die Sitemap liefert WordPress selbst, und der Rest ist überschaubarer Code, den wir einmal
sauber schreiben und in jedes Projekt mitnehmen.

**Nicht das Ziel:** ein eigenes „Rank Math“ nachbauen. Keine Content-Analyse, keine Keyword-Ampel, keine
Analytics im Backend. Dafür gibt es Search Console, und die Ampel hat noch keinen Text besser gemacht.

## 2. Architektur: wer macht was

```
┌──────────────────────────┐   ┌───────────────────────────┐   ┌──────────────────────────────┐
│ META BOX  (Daten)        │   │ BRICKS  (Sichtbares)      │   │ SEO-KERN  (Unsichtbares)     │
│ • Feldgruppe „SEO“       │──▶│ • Templates je Seitentyp  │   │ • <title>, description,      │
│   an allen öffentl.      │   │ • H1, Breadcrumb, FAQ,    │   │   canonical, robots, OG      │
│   Inhaltstypen + Terms   │   │   NAP über dynamische     │   │ • ein JSON-LD-@graph/Seite   │
│ • Fachfelder je CPT      │──▶│   Daten {mb_…}, {echo:…}  │   │ • Sitemap-Regeln (WP-Core)   │
│   (Standort, Leistung …) │   │ • Komponenten (DZ FAQ …)  │   │ • Weiterleitungen, IndexNow  │
│ • Einstellungsseite      │──────────────────────────────────▶│ • Prüf-Befehle (WP-CLI)      │
│   „SEO & Firma“          │   └───────────────────────────┘   └──────────────────────────────┘
└──────────────────────────┘        liest Felder                   liest dieselben Felder
```

**Regel 1 – eine Quelle je Wert.** Jeder Wert (Telefon, Stadtname, FAQ, Preis) steht genau einmal in
Meta Box. Bricks zeigt ihn an, der SEO-Kern schreibt ihn ins Schema. Nie denselben Wert zweimal pflegen.

**Regel 2 – Schema nur aus Sichtbarem.** Was im JSON-LD steht, steht auch auf der Seite (FAQ, Telefon,
Leistungen, Autor). Beide lesen aus derselben Funktion bzw. demselben Feld.

**Regel 3 – Bricks-nativ zuerst.** Alles, was man sieht, ist Bricks: Templates, Query-Loops,
Komponenten, dynamische Daten. Code nur für das, was Bricks nicht kann (Head, JSON-LD, Sitemap-Regeln,
Weiterleitungen, IndexNow). Kein Seiten-Rendering per Shortcode für neue Projekte.

**Regel 4 – kein eigenes Speichern.** Der SEO-Kern hält keine eigenen Tabellen und keine eigenen
Optionen außer über Meta-Box-Felder. Wer den Kern abschaltet, verliert keine Daten.

**Regel 5 – Bricks-eigene SEO-Ausgabe aus.** Bricks kann je Seite Title, Description und Open Graph
setzen. Das skaliert nicht (gilt pro Seite, nicht pro Template; bei Templates ist das Verhalten laut
Bricks-Forum uneinheitlich) und würde mit dem SEO-Kern doppelt ausgeben. Daher: Bricks-SEO- und
Open-Graph-Ausgabe in den Bricks-Einstellungen abschalten bzw. per Filter
`bricks/frontend/disable_opengraph` (und dem SEO-Gegenstück der installierten Bricks-Version) aus dem
SEO-Kern heraus. Die Felder in den Bricks-Seiteneinstellungen bleiben leer.

## 3. Feldmodell in Meta Box

Alle Feldgruppen werden im **Meta Box Builder** (UI) angelegt, damit sie ohne Code änderbar bleiben,
und als JSON-Export im Repo versioniert (`meta-box/seo.json` usw.). Feld-IDs projektübergreifend gleich,
damit der SEO-Kern ohne Anpassung in jedes Projekt passt.

### 3.1 Feldgruppe „SEO“ (an allen öffentlichen Inhaltstypen)

Position: Seitenleiste oder Reiter „SEO“ unter dem Inhalt. Mit **MB Text Limiter** (Teil von AIO)
Zeichenzähler an Title und Description.

| Feld-ID | Typ | Inhalt | Regel / Rückfall |
|---|---|---|---|
| `seo_title` | Text, Limit 60 | Title-Tag ohne Marken-Suffix | leer → Muster des Inhaltstyps (3.3) |
| `seo_description` | Textarea, Limit 160 | Meta Description | leer → Muster, sonst Auszug (155 Z.) |
| `seo_keyword` | Text | Fokus-Keyword, **nur zur Doku** und für den Prüfbericht | wird nicht ausgegeben |
| `seo_keyword_neben` | Text (klonbar) | Nebenbegriffe | nur Doku/Prüfung |
| `seo_noindex` | Schalter | Seite nicht indexieren | an → `noindex,follow`, raus aus Sitemap, kein IndexNow |
| `seo_canonical` | URL | abweichende kanonische URL | nur in Ausnahmefällen; leer = eigene URL |
| `seo_og_image` | Einzelbild | Social-Bild 1200×630 | leer → Beitragsbild → Standardbild |
| `seo_schema_aus` | Schalter | Seiten-spezifisches Schema unterdrücken | Grundgraph bleibt |

Bewusst **nicht** als Feld: OG-Title/OG-Description (= Title/Description), Twitter-Felder (folgen OG),
Robots-Feinheiten wie `max-snippet` (global im Kern), Schema-Typ-Auswahl (ergibt sich aus dem Inhaltstyp,
siehe 7). Je weniger Felder, desto weniger falsch gepflegt.

### 3.2 Term-Felder (Kategorien, Schlagwörter, eigene Taxonomien)

Gleiche Gruppe als **Term Meta** (MB Term Meta): `seo_title`, `seo_description`, `seo_noindex`.
Standard: Taxonomie-Archive `noindex`, außer bewusst gepflegte Hub-Terms mit eigenem Title, H1 und Text.

> **Referenz DIGIZT:** Schlagwort-Archive global noindex, nur die Hub-Tags „haushaltsgeraete-pflegen“
> und „fehler-stoerungen“ bewusst index mit eigenem Title/H1.

### 3.3 Einstellungsseite „SEO & Firma“ (MB Settings Page)

| Bereich | Felder | Verwendung |
|---|---|---|
| Firma | `org_name`, `org_legal_name`, `org_logo`, `org_url`, `org_email`, `org_telefon_e164`, `org_sitz` (Gruppe Straße/PLZ/Ort/Land), `org_same_as` (klonbar) | `Organization`-Knoten |
| Website | `site_suffix` (z. B. „ | DIGIZT“), `site_separator`, `og_standardbild`, `site_suche_aktiv` | Title-Suffix, OG, `SearchAction` |
| Muster je Inhaltstyp | klonbare Gruppe: `typ`, `title_muster`, `description_muster` | Rückfälle, z. B. `{feld:h1} in {feld:location}` |
| Robots | `robots_global` (Standard `max-image-preview:large`), `noindex_typen` (Inhaltstypen/Archive, die nie indexiert werden) | Robots-Meta, Sitemap |
| Verifizierung | `verify_google`, `verify_bing` | `<meta name="…-site-verification">` |
| IndexNow | `indexnow_key` (wird bei Aktivierung erzeugt), `indexnow_aktiv` | 9 |
| Weiterleitungen | klonbare Gruppe `von`, `nach`, `code` (301/302/410), `notiz` | 10 |

**Platzhalter in Mustern:** `{titel}`, `{site}`, `{auszug}`, `{feld:<id>}` (Meta-Box-Feld des Beitrags),
`{feld:<id>@<beziehung>}` (Feld eines verknüpften Beitrags, z. B. Stadt einer Geräteseite),
`{echo:<funktion>}` (freigegebene Funktion, wie in Bricks). Mehr nicht.

### 3.4 Fachfelder für Schema (je Inhaltstyp, projektspezifisch)

Das Schema bedient sich aus den Fachfeldern, die das Projekt ohnehin hat. Der Grundsatz legt nur
**Namen und Formate** fest, damit der Kern sie findet:

| Zweck | Feld-ID (Konvention) | Format |
|---|---|---|
| Ortsname | `location` | „Frankfurt am Main“ |
| PLZ | `plz` | „60311“ |
| Koordinaten | `latitude`, `longitude` | Dezimal mit Punkt |
| Telefon Anzeige / Wahl | `telefon`, `telefon_action` | „069 - 949 472 70“ / **E.164** „+496994947270“ (nur dieses ins Schema) |
| Google-Unternehmensprofil | `url_profile` | kanonische Maps-URL (`https://www.google.com/maps?cid=…`), kein Kurzlink |
| Einsatzgebiet | `area_served` (klonbar) | Orte/Gemeinden, die real bedient werden |
| Öffnungszeiten | `oeffnungszeiten` (klonbare Gruppe Tage/von/bis) oder global in „SEO & Firma“ | |
| FAQ | eine Datenquelle je Projekt (CPT `faq` mit Zuordnung oder Gruppe `faq_items`) | siehe 8.3 |
| Leistung ↔ Gerät/Produkt | Beziehung (MB Relationships) | für `Service`, `OfferCatalog` |

> **Referenz DIGIZT:** Stadtseiten (CPT `reparatur`) tragen genau diese Felder. Fehler der Vergangenheit:
> Telefon im Anzeigeformat im Schema (seit 06.12.2026 E.164), GBP als `share.google`-Kurzlink, Einsatzgebiet
> nur als Stadtname (Umland steht nur im Text).

## 4. Title, Description, Canonical, Robots, Open Graph

Alles im `<head>`, alles aus dem SEO-Kern, alles mit **fester Rückfallkette**:

| Tag | Quelle (erste nicht leere gewinnt) | WordPress-Hook |
|---|---|---|
| `<title>` | `seo_title` → Muster des Typs → WP-Titel; immer + `site_suffix`, außer der Title ist schon ≥ 60 Z. | `pre_get_document_title` (Theme-Support `title-tag`, hat Bricks) |
| `meta description` | `seo_description` → Muster → Auszug gekürzt auf 155 Z. an Wortgrenze | `wp_head` |
| `link rel=canonical` | `seo_canonical` → eigene Permalink-URL (bei Paginierung: Seite n auf sich selbst) | WP-Core `rel_canonical` für Einzelseiten; Archive/Startseite ergänzt der Kern |
| `meta robots` | `seo_noindex` / `noindex_typen` / Suche, 404, Anhänge, paginierte Kommentare → `noindex,follow`; sonst `index,follow,max-image-preview:large` | WP-Core-Robots-API, Filter `wp_robots` |
| Open Graph | `og:title` = Title ohne Suffix, `og:description` = Description, `og:image` = `seo_og_image` → Beitragsbild → Standardbild, `og:type` (`website`/`article`), `og:url` = Canonical, `og:locale` = `de_DE`, `og:site_name` | `wp_head` |
| Twitter | `twitter:card` = `summary_large_image`, Rest erbt von OG | `wp_head` |
| Verifizierung | Felder aus „SEO & Firma“ | `wp_head` |

**Regeln**
- **Title** 50–60 Zeichen inklusive Suffix, Hauptbegriff vorn, Ort/Marke im Title, ein einheitliches
  Suffix je Site. Lange Muster dürfen das Suffix verlieren, nie das Keyword.
- **Description** 128–148 Zeichen (DIGIZT-Regel, gilt als Standard), je Seite eigener Einstieg, keine
  Zahlen, die veralten können („in 11 Städten“) – oder sie kommen aus `{echo:…}`.
- **Canonical** immer selbstreferenzierend, außer bei echten Dubletten. Nie auf eine andere Sprache,
  nie auf eine noindex-Seite.
- **noindex und Canonical nicht kombinieren**, noindex-Seiten nie in die Sitemap, nie per IndexNow melden.
- **Staging** bekommt global `noindex,nofollow` (WP-Einstellung „Suchmaschinen davon abhalten“) und keine
  IndexNow-Meldungen. Der Kern prüft das über `wp_get_environment_type()`.

> **Referenz DIGIZT:** Title-Suffixe waren uneinheitlich (41× „| DIGIZT Kundendienst vor Ort“, 14×
> „| DIGIZT Kundendienst“), Startseite ohne Marke, fünf Hub-Descriptions mit veralteter Städtezahl
> (PR #24, PR #44). Mit festem `site_suffix` und Muster je Typ kann das nicht mehr auseinanderlaufen.

## 5. Sitemap und robots.txt

**WordPress-Core-Sitemap** (`/wp-sitemap.xml`, seit WP 5.5) statt Plugin-Sitemap. Der Kern regelt nur:

| Regel | Hook |
|---|---|
| Inhaltstypen raus, die nicht öffentlich sein sollen (FAQ-CPT, Stammdaten, Bricks-Templates, Nutzer-Sitemap) | `wp_sitemaps_post_types`, `wp_sitemaps_add_provider` (Nutzer raus) |
| Taxonomien raus, außer bewusst indexierte Hub-Terms | `wp_sitemaps_taxonomies`, `wp_sitemaps_taxonomies_query_args` |
| Beiträge mit `seo_noindex` raus | `wp_sitemaps_posts_query_args` (`meta_query`) |
| `lastmod` ergänzen (Core liefert keins) | `wp_sitemaps_posts_entry` → `post_modified_gmt` |
| CPT-Archive, die weiterleiten, raus | Archiv gar nicht erst `has_archive` setzen oder aus Provider filtern |
| Bilder | nicht nötig; Google findet Bilder über die Seiten |

**Bei Umstellung:** `/sitemap_index.xml` (Rank Math/Yoast) per 301 auf `/wp-sitemap.xml`, in der Search
Console die neue Sitemap einreichen, die alte nach 4 Wochen entfernen.

**robots.txt** über Filter `robots_txt`: `Sitemap:`-Zeile, `/wp-admin/` mit Ausnahme `admin-ajax.php`.
Keine Sperren für CSS/JS. Auf Staging `Disallow: /`.

**Kein Cache-Problem mehr:** Die Core-Sitemap wird bei jedem Abruf erzeugt (Page-Cache für `/wp-sitemap*`
ausnehmen). Neue Seiten erscheinen sofort, ohne „Einstellungen speichern“.

> **Referenz DIGIZT:** Neue Stadt- und Geräteseiten erschienen erst nach „Rank Math → Sitemap-Einstellungen
> speichern“ (22.11.2026, Frankfurt). Das Archiv `/reparatur/` musste per Filter raus. Beides entfällt.

## 6. Breadcrumbs

**Ein Pfad, zwei Ausgaben.** Der SEO-Kern berechnet den Pfad einer Seite einmal
(`seo_breadcrumb_trail()`); daraus entstehen sowohl die sichtbare Breadcrumb als auch `BreadcrumbList`.
So können beide nie auseinanderlaufen.

- **Sichtbar in Bricks:** Komponente „Breadcrumb“ mit einem Query-Loop über den Pfad (eigener Query-Typ
  des Kerns, wie bei DZ FAQ) – voll gestaltbar im Editor. Die native Bricks-Breadcrumb-Element-Variante ist
  zulässig, wenn ihr Pfad im Test mit `BreadcrumbList` übereinstimmt (Anhang B).
- **Regeln für den Pfad:** Startseite → (Hub/Übersicht) → Seite. Archive, die weiterleiten, tauchen nicht
  auf. CPT-Seiten hängen unter ihrer fachlichen Übersicht, nicht unter dem technischen Archiv. Pfad-Regeln
  je Inhaltstyp als Feld in „SEO & Firma“ (Elternseite je Typ), nicht im Code.
- Startseite hat keine Breadcrumb.

> **Referenz DIGIZT:** Stadtseite = Startseite → Stadt (der Archiv-Eintrag `/reparatur/` wurde per Filter
> entfernt, weil das Archiv auf `/` umleitet). Geräteseite sinnvoll: Startseite → Gerät-Übersicht → Gerät in Stadt.

## 7. Schema/JSON-LD

### 7.1 Grundregeln
1. **Ein `<script type="application/ld+json">` mit einem `@graph` pro Seite.** Keine zweiten Scripts aus
   Snippets, Komponenten oder Plugins.
2. **Stabile `@id`** für jeden Knoten nach festem Muster (7.2). Verknüpfungen nur über `@id`, nie über
   eingebettete Kopien.
3. **Nur Sichtbares** (Regel 2). Keine Bewertungen ohne echte, verknüpfte Quelle. Kein `HowTo` (Google zeigt
   seit 2023 keine HowTo-Rich-Results). FAQPage nur aus den sichtbar ausgegebenen Fragen.
4. **Dachfirma ist `Organization`**, nicht `LocalBusiness`, wenn es Servicegebiets-Profile ohne Adresse gibt.
   Standorte sind `LocalBusiness` (Subtyp, z. B. `HomeAndConstructionBusiness`/passend) mit
   `parentOrganization`.
5. **NAP identisch** mit sichtbarer Seite und Google-Unternehmensprofil (Name, Telefon in E.164, Ort, PLZ, Profil-URL).
6. **Leere Felder erzeugen keine leeren Eigenschaften** (kein `"sameAs": [""]`).
7. **JSON sauber kodieren:** `wp_json_encode( $graph, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES )`,
   Texte vorher mit `wp_strip_all_tags()` und `html_entity_decode()`. Kein `wp_kses` über die fertige Ausgabe
   (sonst „&amp;“).

### 7.2 `@id`-Muster

| Knoten | `@id` |
|---|---|
| Organisation | `{home}/#organization` |
| Logo | `{home}/#logo` |
| Website | `{home}/#website` |
| Seite | `{url}#webpage` |
| Breadcrumb | `{url}#breadcrumb` |
| Hauptbild | `{url}#primaryimage` |
| Standort | `{standort-url}#localbusiness` |
| Leistung | `{url}#service` |
| FAQ | `{url}#faq` |
| Artikel | `{url}#article` |
| Autor | `{home}/#/person/{user-slug}` |

Die Muster sind **mit Rank Math kompatibel** (`#organization`, `#website`, `#webpage`, `#breadcrumb`). Bei
einer Migration ändern sich die IDs nicht; bei DIGIZT gilt seit 06.12.2026 bereits `#localbusiness`.

### 7.3 Typen je Seitentyp (Baukasten)

| Seitentyp | Knoten im Graph |
|---|---|
| **Immer** | `Organization` (+`logo`, `sameAs`, `areaServed` = aktive Standorte), `WebSite` (+`SearchAction` nur wenn Suche aktiv), `WebPage` bzw. `CollectionPage`/`AboutPage`/`ContactPage` (`isPartOf` → Website, `breadcrumb`, `primaryImageOfPage`), `BreadcrumbList` (außer Startseite) |
| **Startseite** | + `Service` (Kernleistung, `provider` → Organisation, `areaServed`) |
| **Standortseite** (z. B. Stadt) | + `LocalBusiness` (`@id` Standort, `parentOrganization`, `telephone` E.164, `address` ohne Straße bei Servicegebiet, `geo`, `areaServed` Liste, `sameAs` GBP, `openingHoursSpecification`, `hasOfferCatalog` aus echten Leistungsseiten mit `url`); `WebPage.about` → Standort |
| **Leistung × Standort** (z. B. Gerät in Stadt) | + `Service` (`provider` → `{standort}#localbusiness`, `areaServed` = Standort-Gebiet, `serviceType`) |
| **Leistungsübersicht** (bundesweit) | + `Service` (`provider` → Organisation, `areaServed` = alle aktiven Standorte) |
| **Marken-/Herstellerseite** | + `Service` („Freier {Marke}-Kundendienst“, `brand` als `Brand` nur mit Namen, kein Logo) |
| **Ratgeber/Blog-Artikel** | + `Article`/`BlogPosting` (einmal; `author` → Person, `publisher` → Organisation, `datePublished`/`dateModified`, `image`, `articleSection`), `Person` (ohne Gravatar; Foto nur aus eigenem Profilfeld) |
| **Archive** | `CollectionPage` (+ optional `ItemList` der gelisteten Beiträge) |
| **Kontakt** | `ContactPage` |
| **Seite mit sichtbarer FAQ** | + `FAQPage` (`@id` `{url}#faq`, `isPartOf` → WebPage). Schadet nicht, Rich Results gibt es dafür aber kaum noch. |
| **Erweiterungen bei Bedarf** | `Product`/`Offer` (Shop), `Event`, `JobPosting`, `VideoObject` – nur wenn der Inhalt wirklich da ist |

Der Kern ordnet Inhaltstypen den Bausteinen über eine kleine Zuordnung in „SEO & Firma“ zu
(Inhaltstyp → Rolle: `standort`, `leistung_standort`, `leistung`, `marke`, `artikel`, `seite`). Neue Projekte
konfigurieren nur diese Zuordnung und die Feld-IDs, kein Code.

### 7.4 Erweiterbarkeit

Je Baustein ein Filter, z. B. `seo_kern/schema/standort`, `seo_kern/schema/graph`. Projekt-Besonderheiten
(DIGIZT: Ludwigshafen und Mannheim teilen bewusst eine Nummer) gehören als kurzer, kommentierter Filter in
ein projektspezifisches Snippet, nicht in den Kern.

## 8. Umsetzung in Bricks

### 8.1 Templates je Seitentyp
Jeder Inhaltstyp hat **ein** Bricks-Template (Single) mit Bedingung auf den Inhaltstyp, Archive ein
Archiv-Template. Inhalte kommen über dynamische Daten:
- Meta-Box-Felder: `{mb_<feldgruppe>_<feld>}` bzw. der Picker „Meta Box“ im Editor.
- Verknüpfte Daten (Stadt einer Geräteseite): Query-Loop über die Meta-Box-Beziehung, darin die Felder.
- Zentrale Werte: `{echo:<funktion>}` (Funktion in `bricks/code/echo_function_names` **anhängen**, nie eine eigene Liste zurückgeben).

### 8.2 Was im Template SEO-relevant ist
| Element | Regel |
|---|---|
| **H1** | genau eine je Seite, im Template fest als Überschrift-Element mit dynamischem Feld (`{mb_…_h1}` → Rückfall `{post_title}`) |
| Überschriften-Hierarchie | H2/H3 im Template festlegen, nicht dem Redakteur überlassen |
| **Bilder** | Alt-Text aus der Mediathek (Bricks übernimmt ihn), `loading="lazy"` außer Hero, Hero mit `fetchpriority="high"` |
| **Interne Links** | Query-Loops statt händischer Linklisten (neue Seiten erscheinen automatisch, geschlossene verschwinden) |
| **NAP** (Telefon, Ort) | nur über dynamische Daten aus dem Standort, nie getippt |
| Skip-Links | Bricks-Skip-Links ggf. aus, eigene mit `data-nosnippet` (sonst landen sie im Snippet) |
| `data-nosnippet` | an Cookie-Hinweisen, Skip-Links, wiederkehrenden Hinweisboxen |

### 8.3 Komponenten, die Schema speisen
Wiederverwendbare Bricks-**Komponenten** mit eigener Query-Art, die der SEO-Kern registriert:
- **FAQ** (Referenz: „DZ FAQ“, Query-Typ `dz_faq`): Die Komponente gibt die Fragen sichtbar aus; der Kern
  ruft dieselbe Datenfunktion (`seo_faq_items( $post_id )`) für `FAQPage` auf. Eine FAQ, eine Quelle, genau
  einmal im Graph – auch wenn die Komponente zweimal auf der Seite steht.
- **Breadcrumb** (siehe 6).
- **Standort-Kasten / NAP** (Telefon, Gebiet, Öffnungszeiten) aus den Standortfeldern.

Damit bleibt alles im Bricks-Editor bedienbar: Gestaltung, Position, Texte. Schema entsteht ohne weiteres Zutun.

### 8.4 Was nicht in Bricks gehört
- `<head>`-Tags und JSON-LD (kein Code-Element mit `<script type="application/ld+json">` in Templates:
  nicht versioniert, nicht prüfbar, doppelt bei Template-Verschachtelung).
- Seiteneinstellungen „SEO“ der Bricks-Seiten: bleiben leer (Regel 5).

## 9. IndexNow

Kleines Modul im Kern statt Plugin (ein Plugin wie das offizielle von Microsoft/Bing würde Speichervorgänge
melden, aber nicht die Fälle, die uns bisher Arbeit gemacht haben):

- **Schlüssel**: in „SEO & Firma“, ausgeliefert unter `/{key}.txt` (Rewrite oder `template_redirect`).
- **Automatisch** bei `transition_post_status` → `publish` und bei Änderung eines veröffentlichten Beitrags
  eines öffentlichen Typs. Nicht bei `seo_noindex`, nicht auf Staging, nicht bei Revisionen/Autosave.
  Sammeln und **einmal am Ende des Requests** senden (`shutdown`), max. 10 000 URLs je Aufruf an
  `https://api.indexnow.org/indexnow`.
- **Abhängige URLs mitmelden:** Wird ein Standort geändert, melden sich seine Leistungsseiten mit (Feld-
  Beziehung bekannt). Wird ein Template oder „SEO & Firma“ gespeichert, meldet der Kern **alle** URLs der
  betroffenen Inhaltstypen.
- **Manuell:** `wp seo-kern indexnow <url|--typ=…|--alle>` und eine Funktion `seo_kern_indexnow( $urls )`
  für Skripte. Jede Skript-Änderung endet mit diesem Aufruf.
- **Protokoll**: letzte 50 Meldungen mit Statuscode als Admin-Hinweis auf der Einstellungsseite.

> **Referenz DIGIZT:** Rank Math meldete nur beim Speichern; Geräte- und Markenseiten waren nicht einmal als
> Auto-Typ gewählt (02.12.: 94 URLs nachgemeldet). Jede Skript-Änderung brauchte eine manuelle Meldung (144 URLs
> am 06.12.). Mit abhängigen URLs und dem CLI-Befehl wird das Regelfall statt Merkposten.

## 10. Weiterleitungen und 404

| Fall | Wo |
|---|---|
| **Redaktionelle Weiterleitungen** (Standort geschlossen, Slug geändert, alte Ratgeber-URL) | klonbare Gruppe in „SEO & Firma“ (`von`, `nach`, `code`, `notiz`); der Kern prüft früh in `template_redirect` gegen eine gecachte Map (exakter Pfad, optional Präfix mit `*`). Im Backend sichtbar und pflegbar, im Repo per Meta-Box-Export versioniert. |
| **Slug-Änderung** an veröffentlichten Seiten | Der Kern legt beim Speichern automatisch einen Eintrag „alter Pfad → neue URL“ an (WordPress' eigenes `_wp_old_slug` greift nur für Beiträge und nicht für alle Muster). |
| **Strukturelle Muster** (Domainwechsel, `http`→`https`, `www`, Regex über Hunderte URLs) | Server (Plesk/nginx), dokumentiert im Repo. |
| **Gelöschte Inhalte ohne Nachfolger** | `410` statt 404, wenn bewusst entfernt. |
| **Standort-Schließung** | **301 auf den nächsten aktiven Standort** (nie 404), Standort auf Entwurf → fällt automatisch aus Sitemap, `areaServed`, Navigation, Formular-Regionen. |
| **404-Überwachung** | kein Plugin-Monitor; Search Console „Seiten → Nicht gefunden“ und Server-Log reichen. Optional: kleiner Zähler im Kern (Transient, Top 50), nur wenn ein Projekt ihn braucht. |

Regeln: keine Ketten (A→B→C wird A→C), nie auf eine noindex- oder Weiterleitungsseite, interne Links immer auf
das Ziel, nicht auf die alte URL.

## 11. Der SEO-Kern: Aufbau, Code-Budget, Regeln

**Form:** ein Plugin `seo-kern` (MU-Plugin oder normales Plugin), eigenes Repo, versioniert mit Tags
(`seo-v1.0` …). Jede Site notiert im README, welche Version sie trägt (wie beim Design System). Wenn **DA-SEO**
(Digital Avenue) diese Rolle übernimmt, gilt dieser Grundsatz als Pflichtenheft für DA-SEO (siehe 15).

```
seo-kern/
  seo-kern.php          Laden, Einstellungen, Konstanten, Umgebung (Staging-Schutz)
  inc/felder.php        nur Feld-Zugriff (rwmb_meta) + Rückfallketten, keine Feld-Definitionen
  inc/head.php          title, description, canonical, robots, OG, Verifizierung
  inc/schema.php        Graph-Aufbau, Bausteine je Rolle, Filter
  inc/breadcrumb.php    Pfad-Berechnung + Bricks-Query-Typ
  inc/faq.php           FAQ-Datenquelle + Bricks-Query-Typ (falls Projekt FAQ nutzt)
  inc/sitemap.php       Core-Sitemap-Regeln, robots.txt
  inc/redirects.php     Weiterleitungen, Slug-Historie
  inc/indexnow.php      Schlüssel, Sammeln, Senden, Protokoll
  inc/cli.php           wp seo-kern pruefen | indexnow | export
  meta-box/*.json       Feldgruppen „SEO“, „SEO & Firma“ (Import in Meta Box Builder)
  README.md             Aufbau, Pflege, Rollback
```

**Code-Budget:** Ziel unter 1 200 Zeilen gesamt, keine Abhängigkeiten außer Meta Box und WordPress, keine
eigenen Tabellen, keine JS-Oberfläche. Jede Datei beginnt mit einem Kommentar „Was / Warum / Pflege“.

**`wp seo-kern pruefen`** erzeugt einen Bericht über alle Sitemap-URLs (oder eine Liste): Title-/Description-
Länge, Dubletten, fehlende H1, Canonical ≠ URL, noindex in Sitemap, JSON-LD gültig (parsebar), doppelte Typen
oder `@id`, verwaiste `@id`-Verweise, Pflichtfelder je Rolle (Standort ohne Telefon, ohne Koordinaten).
Derselbe Bericht speist den wöchentlichen Website-Check.

## 12. Migration weg von Rank Math

**Grundsatz:** URLs, Titles, Descriptions, Canonicals und Robots bleiben **inhaltlich gleich**. Nur die Technik
darunter wechselt. Schema-Verbesserungen und Inhaltsänderungen werden getrennt und danach ausgerollt.

### 12.1 Ablauf (Staging → Live)
1. **Ist-Stand sichern:** Rank-Math-Einstellungen exportieren (Status & Tools → Sichern), Schema-Vorlagen
   notieren, Weiterleitungen als CSV exportieren, und **für alle Sitemap-URLs** Title, Description, Canonical,
   Robots, OG und JSON-LD archivieren (Crawl, gedrosselt; Live drosselt bei > 2 Abrufen/s).
2. **Felder anlegen** (Meta-Box-JSON importieren) und **Werte übernehmen** per WP-CLI-Skript (Mapping 12.2).
   Rank-Math-Variablen (`%title%`, `%sep%`, `%sitename%`, `%customfield(x)%`) auflösen bzw. in Kern-Platzhalter
   übersetzen. Rank-Math-Post-Meta **nicht löschen** (Rollback).
3. **SEO-Kern auf Staging aktivieren** im Modus „Vorschau“: gibt nichts aus, schreibt aber je URL die geplante
   Ausgabe in einen Bericht.
4. **Diff je URL:** alte (Rank Math) gegen neue Ausgabe. Abweichungen bei Title/Description/Canonical/Robots
   müssen 0 sein oder einzeln begründet. Schema-Diff je Seitentyp prüfen (Anhang B), Rich-Results-Test und
   Schema-Validator je Seitentyp.
5. **Umschalten auf Staging:** Rank Math deaktivieren, Kern „aktiv“, Bricks-SEO/OG aus, alte Snippet-Ausgaben
   (Schema, Breadcrumb-Filter) aus. Nochmal crawlen: nur noch ein Title, eine Description, ein Graph je Seite.
6. **Live** erst nach Freigabe, gleicher Ablauf; danach Caches leeren, `/sitemap_index.xml` → `/wp-sitemap.xml`,
   Sitemap in der Search Console einreichen, **alle URLs per IndexNow melden**.
7. **Beobachten 4–6 Wochen:** Search Console (Indexierung, Verbesserungen/Rich Results, Impressionen der
   Hauptbegriffe je Seitentyp), Google-Profile auf Warnungen. Rank Math erst danach deinstallieren, Post-Meta
   `rank_math_*` nach 3 Monaten per Skript entfernen.

**Rollback:** Kern deaktivieren, Rank Math aktivieren. Weil Rank-Math-Daten bis Schritt 7 unangetastet bleiben,
ist das jederzeit in einer Minute möglich.

### 12.2 Feld-Mapping Rank Math → Meta Box

| Rank Math (Post-Meta / Option) | SEO-Kern |
|---|---|
| `rank_math_title` | `seo_title` (Variablen aufgelöst, Suffix entfernen, wenn = `site_suffix`) |
| `rank_math_description` | `seo_description` |
| `rank_math_focus_keyword` (kommagetrennt) | erstes → `seo_keyword`, Rest → `seo_keyword_neben` |
| `rank_math_robots` (Array, enthält `noindex`) | `seo_noindex` |
| `rank_math_canonical_url` | `seo_canonical` |
| `rank_math_facebook_image` / `_id` | `seo_og_image` |
| `rank_math_schema_*` (am Beitrag gespeichertes Schema) | entfällt; Rolle des Inhaltstyps übernimmt; Sonderfälle als Filter |
| Term-Meta `rank_math_title`/`_description`/`_robots` | Term-Felder 3.2 |
| Option Titel & Meta → Muster je Typ | Gruppe „Muster je Inhaltstyp“ |
| Option Lokale SEO (Firma, Logo, Adresse, Telefon, `sameAs`) | Bereich „Firma“ |
| Tabelle `wp_rank_math_redirections` | Gruppe „Weiterleitungen“ (Server-Muster separat) |
| Instant-Indexing-Schlüssel | `indexnow_key` (gleichen Schlüssel übernehmen, Datei-URL bleibt gültig) |
| Breadcrumb-Einstellungen/Shortcode | Komponente „Breadcrumb“ |
| `llms.txt`, Bild-SEO, 404-Monitor, Analytics | entfällt (bei Bedarf statische `llms.txt` aus dem Kern-Befehl `export`) |

## 13. Pflege, Prüfung, Monitoring

**Redaktion (ohne Code)**
- Neue Seite: Inhalt + Felder „SEO“ füllen (oder leer lassen, dann greift das Muster). Zeichenzähler beachten.
- Neuer Standort: Fachfelder füllen, veröffentlichen. Sitemap, `areaServed`, Navigation, Formular, IndexNow
  passieren automatisch.
- Standort schließen: auf Entwurf + Weiterleitung eintragen.
- **Admin-Spalten** (MB Admin Columns): Title-Länge, Description-Länge, noindex – je Inhaltstyp in der Liste
  sichtbar und sortierbar. Fehlstellen sieht man ohne Werkzeug.

**Technik nach jeder Änderung**
1. Staging zuerst, dann Live.
2. `wp seo-kern pruefen` gegen die betroffenen Seitentypen.
3. Caches leeren (Page-Cache, Objekt-Cache).
4. IndexNow (bei Skript-Änderungen automatisch über `seo_kern_indexnow()`).
5. Doku: `wp-changes/<datum>-<thema>/README.md`, `LOG.md`, Handbuch.

**Wöchentlich (Website-Check)**: Prüfbericht des Kerns + Scan auf verbotene Begriffe (z. B. „Festpreis“) +
Stichprobe Rich-Results-Test je Seitentyp im Wechsel.

**Monatlich**: Search Console – Indexierung (ausgeschlossene Seiten, Grund), Verbesserungen, Hauptbegriffe je
Seitentyp; Abgleich NAP Website ↔ Google-Profile.

## 14. Redaktionelle Regeln, die immer gelten

- Ein Hauptbegriff je Seite in URL, Title, H1 und Anfang der Description; Varianten (DIGIZT: „Hausgeräte“/
  „Haushaltsgeräte“, „Spülmaschine“/„Geschirrspüler“) bewusst verteilt, nicht vereinheitlicht.
- Je Standort eigene Texte, eigene FAQ, eigener Description-Einstieg (kein Duplicate Content bei vielen
  Standortseiten). Keine Stadtteil-Unterseiten (Doorway-Risiko).
- Zentrale Werte (Preise, Anzahl Standorte, Telefon) nur über Felder/`{echo:…}`/Shortcode, nie getippt –
  auch nicht in Description-Mustern.
- Markennamen nur beschreibend, keine Logos, Disclaimer auf Markenseiten; Wording des Projekts gilt auch im
  Schema (DIGIZT: „Freier Kundendienst“, nie „Hersteller-Kundendienst“, nie „Festpreis“).
- Keine Bewertungssterne ohne echte Quelle.

## 15. Offene Entscheidungen (für Nils)

1. **SEO-Kern selbst bauen oder DA-SEO?** Empfehlung: DA-SEO baut genau diesen Umfang (Felder in Meta Box,
   keine eigenen Masken), dieses Dokument ist das Pflichtenheft. Ohne DA-SEO: `seo-kern` als eigenes Repo.
2. **Weiterleitungen** in Meta Box (Empfehlung, bis ca. 300 Einträge) oder dauerhaft auf Server-Ebene.
3. **Pilot:** Empfehlung zuerst die Holding digizt.de (wenige Seiten, noch kein Umbau), dann
   digizt-haushaltsgeraete.de nach Ablauf 12.
4. **Organisationstyp DIGIZT:** von `LocalBusiness` auf `Organization` umstellen (Empfehlung, passt zu den
   Servicegebiets-Profilen) – erst nach der Migration, getrennt beobachten.

---

## Anhang A: Beispiel-Graph einer Standortseite

Referenz DIGIZT, Stadtseite Köln, so wie der SEO-Kern sie ausgeben soll (gekürzt):

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://digizt-haushaltsgeraete.de/#organization",
      "name": "Digizt Haushaltsgeräte",
      "legalName": "Digizt GmbH",
      "url": "https://digizt-haushaltsgeraete.de/",
      "logo": { "@id": "https://digizt-haushaltsgeraete.de/#logo" },
      "sameAs": ["https://digizt.de/"],
      "areaServed": [{ "@type": "City", "name": "Bonn" }, { "@type": "City", "name": "Köln" }]
    },
    {
      "@type": "WebSite",
      "@id": "https://digizt-haushaltsgeraete.de/#website",
      "url": "https://digizt-haushaltsgeraete.de/",
      "name": "Digizt Haushaltsgeräte",
      "publisher": { "@id": "https://digizt-haushaltsgeraete.de/#organization" },
      "inLanguage": "de-DE"
    },
    {
      "@type": "WebPage",
      "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#webpage",
      "url": "https://digizt-haushaltsgeraete.de/reparatur/koeln/",
      "name": "Haushaltsgeräte Reparatur Köln …",
      "isPartOf": { "@id": "https://digizt-haushaltsgeraete.de/#website" },
      "about": { "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#localbusiness" },
      "breadcrumb": { "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#breadcrumb" }
    },
    {
      "@type": "LocalBusiness",
      "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#localbusiness",
      "name": "Digizt Haushaltsgeräte Reparatur Köln",
      "url": "https://digizt-haushaltsgeraete.de/reparatur/koeln/",
      "parentOrganization": { "@id": "https://digizt-haushaltsgeraete.de/#organization" },
      "telephone": "+4922170004240",
      "address": { "@type": "PostalAddress", "postalCode": "50667", "addressLocality": "Köln", "addressCountry": "DE" },
      "geo": { "@type": "GeoCoordinates", "latitude": 50.9375, "longitude": 6.9603 },
      "areaServed": [{ "@type": "City", "name": "Köln" }, { "@type": "City", "name": "Leverkusen" }],
      "sameAs": ["https://www.google.com/maps?cid=…"],
      "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Haushaltsgeräte-Reparatur in Köln",
        "itemListElement": [
          { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Waschmaschine Reparatur Köln",
            "url": "https://digizt-haushaltsgeraete.de/waschmaschine-reparatur-koeln/" } }
        ]
      }
    },
    {
      "@type": "BreadcrumbList",
      "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#breadcrumb",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Startseite", "item": "https://digizt-haushaltsgeraete.de/" },
        { "@type": "ListItem", "position": 2, "name": "Köln" }
      ]
    },
    {
      "@type": "FAQPage",
      "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#faq",
      "isPartOf": { "@id": "https://digizt-haushaltsgeraete.de/reparatur/koeln/#webpage" },
      "mainEntity": [
        { "@type": "Question", "name": "…", "acceptedAnswer": { "@type": "Answer", "text": "…" } }
      ]
    }
  ]
}
```

Hinweise: Umlandorte in `areaServed` nur, wenn sie wirklich bedient werden und auf der Seite stehen
(Beispiel Leverkusen ist Platzhalter). Name des Standorts einheitlich in allen Knoten; Namen und NAP bei der Migration 1:1 vom heutigen Live-Stand übernehmen, damit die Zuordnung zu den Google-Profilen nicht wackelt.

## Anhang B: Prüfliste je Seitentyp

Für jeden Seitentyp eine Beispiel-URL, nach jeder Änderung und bei der Migration:

- [ ] genau ein `<title>`, eine `description`, ein `canonical`, ein `robots`
- [ ] Title 50–60 Z. mit Suffix, Description 128–148 Z., keine Dublette site-weit
- [ ] Canonical = eigene URL (oder begründete Ausnahme)
- [ ] noindex-Seiten nicht in der Sitemap, indexierbare drin, `lastmod` gesetzt
- [ ] genau ein JSON-LD-Script, parsebar, keine doppelte `@id`, kein doppelter Typ (außer bewusst)
- [ ] alle `@id`-Verweise zeigen auf Knoten im selben Graph oder auf `#organization`/`#website`
- [ ] Breadcrumb sichtbar = `BreadcrumbList`
- [ ] FAQPage-Fragen = sichtbare Fragen, Antworten ohne HTML
- [ ] NAP im Schema = sichtbar = Google-Profil, Telefon E.164
- [ ] keine leeren Eigenschaften, kein „&amp;“, keine HTML-Reste
- [ ] Rich-Results-Test ohne Fehler; Schema-Validator (validator.schema.org) ohne Fehler
- [ ] OG-Bild vorhanden, 1200×630, absolut verlinkt
- [ ] Staging: `noindex,nofollow`, keine IndexNow-Meldung

## Anhang C: Referenz DIGIZT auf einen Blick

| Seitentyp | Inhaltstyp | Rolle im Kern | Heutige Quelle (Rank Math + Snippets) |
|---|---|---|---|
| Startseite `/` | Seite | `seite` + Startseiten-Service | RM Grundgraph + Service am Beitrag, FAQ Snippet 16 |
| Stadtseiten `/reparatur/{stadt}/` (11) | `reparatur` | `standort` | RM-Vorlage 1464 + `dz-seo.php` (`@id`, `parentOrganization`), FAQ Snippet 16 |
| Geräteseiten `/{gerät}-reparatur-{stadt}/` (66) | `geraeteservice` | `leistung_standort` | Snippet 11 (`Service`, `provider` → Stadt-`@id`) |
| Geräte-Übersichten `/{gerät}-reparatur/` (6) | Seite + `geraet` | `leistung` | Snippet 11 |
| Markenseiten `/kundendienst/{marke}/` (30) | `hersteller` | `marke` | Snippet 17 |
| Ratgeber `/ratgeber/{slug}/` (30) | Beitrag | `artikel` | RM Article + Person, FAQ Snippet 16 |
| Archive `/kundendienst/`, `/ratgeber/` | Archiv | `seite` (`CollectionPage`) | RM |

Was dort beim Wechsel wegfällt: Filter in `dz-seo.php` (Sitemap-Archiv, `areaServed`, Grundgraph, Breadcrumb),
Schema-Teile in Snippets 11/16/17 (Datenfunktionen wie `dz_faq_get_items()` bleiben und werden vom Kern
genutzt), RM-Vorlagen 1464/1488, 19 RM-Weiterleitungen (→ Gruppe „Weiterleitungen“), Instant Indexing.
Ausführlicher Ist-Stand: `infrastruktur/handover-schema-da-seo.md` (06.12.2026) und
`wp-changes/2026-12-06-schema-verknuepfung/` im Repo `digizt-haushaltsgeraete`.

---

*Quellen und Belege: Projekt „Digizt Haushaltsgeräte“ (Handover Schema an DA-SEO 06.12.2026, wp-changes
2026-12-02-title-suffixe, 2026-12-06-schema-verknuepfung, PR #44 SEO-Audit 09.12.2026, LOG.md, Handbuch Kapitel
SEO). WordPress-Core-Hooks: Sitemaps (`wp_sitemaps_*`, seit WP 5.5), Robots-API (`wp_robots`, seit 5.7),
`pre_get_document_title`, `robots_txt`. Bricks: Filter `bricks/frontend/disable_opengraph` (Bricks Academy);
Verhalten der Bricks-Seiten-SEO bei Templates laut Bricks-Forum – vor dem Bau auf der installierten
Bricks-Version prüfen. IndexNow-Endpunkt `api.indexnow.org`.*
