#!/usr/bin/env python3
"""Baut den Elementbaum der Branchenseite „Arztpraxen“ (Post 163) aus dem Muster Heilberufe (196).

Aufbau wie Heilberufe: Hero, Kennen Sie das, Leistungen (3 Feature-Blöcke), Betreuung
(Concierge: Urlaubs-Service), Recruiting, Aus einer Hand (4 Kacheln), Referenzen,
Digital-Check, FAQ, Kontakt (Formular-Template 165).
Texte: prototype/src/pages/praxen.html, auf vier Bereiche und „alles aus einer Hand“ gezogen.

Aufruf: build-arztpraxen.py <e196.json> <out.json>
Danach: mcpcall.py bricks/set-page-elements out.json
"""
import json, sys, copy

src = json.load(open(sys.argv[1]))["data"]["elements"]
S = {e["id"]: e for e in src}
OUT = []

def neu(alt_id, neu_id, parent, **over):
    """Kopie eines Heilberufe-Elements mit neuer ID, neuem Parent und überschriebenen Feldern."""
    e = copy.deepcopy(S[alt_id])
    e["id"] = neu_id
    e["parent"] = parent
    e["children"] = []
    e.pop("slotChildren", None)
    for k, v in over.items():
        if k == "settings":
            e["settings"] = {**(e.get("settings") or {}), **v}
        elif k == "properties":
            e["properties"] = {**(e.get("properties") or {}), **v}
        else:
            e[k] = v
    OUT.append(e)
    if parent and parent != 0:
        P = next(x for x in OUT if x["id"] == parent)
        P["children"].append(neu_id)
    return e

def slot(comp_id, slot_id):
    e = next(x for x in OUT if x["id"] == comp_id)
    e["slotChildren"] = {slot_id: list(e["children"])}

def bild(i, url):
    return {"id": i, "url": f"https://relaunch.digital-avenue.de/wp-content/uploads/2026/09/{url}", "size": "large"}

def text(alt_id, neu_id, parent, t):
    return neu(alt_id, neu_id, parent, settings={"text": t})

def punkte(parent, prefix, texte):
    for n, t in enumerate(texte, 1):
        neu("hbf101", f"{prefix}{n:02d}", parent, properties={"text": t})

# 1 Hero
neu("hbhero", "aphero", 0, properties={
    "eyebrow": "Für Arztpraxen",
    "titel": "Weniger Telefon am Tresen. <strong>Mehr Zeit für Patienten.</strong>",
    "lead": "Telefonanlage, Online-Termine, Website und Google-Profil für Ihre Praxis: eingerichtet, verbunden und betreut aus einer Hand. Persönlich aus Hamburg und Rostock.",
    "button1text": "Digital-Check für Ihre Praxis",
    "button1link": {"type": "external", "url": "#digital-check-info"},
    "button2text": "Was wir übernehmen",
    "button2link": {"type": "external", "url": "#leistungen"},
    "bild": bild(90, "m09-arzt-sprechzimmer-lachend.jpg"),
    "alt": "Ein Hausarzt sitzt entspannt auf der Kante seines Schreibtischs und lacht.",
    "ausschnitt": "74% 45%",
    "kartelabel": "Montag, 8:02 Uhr",
    "kartestatus": "läuft",
    "kartetitel": "14 Termine über Nacht online gebucht, 0 Anrufe dafür.",
})

# 2 Kennen Sie das
neu("hbpsec", "appsec", 0)
neu("hbpcon", "appcon", "appsec")
neu("hbphed", "apphed", "appcon")
text("hbpeye", "appeye", "apphed", "Kennen Sie das?")
text("hbph20", "apph20", "apphed", "Drei Sätze, die wir in Praxen oft hören.")
neu("hbpgrd", "appgrd", "appcon")
for n, (z, c) in enumerate([
    ("„Montags um acht steht das Telefon nicht still, und die Hälfte will nur ein Rezept.“",
     "Eine Telefonanlage mit Ansagemenü nimmt Rezept- und Überweisungswünsche auf, bevor jemand abhebt. Ihr Team telefoniert mit denen, die es wirklich brauchen."),
    ("„Wir suchen seit Monaten eine MFA. Auf die Anzeige meldet sich niemand.“",
     "Wer heute eine Stelle sucht, googelt und bewirbt sich vom Handy. Eine Karriereseite, die gefunden wird, und eine Bewerbung in zwei Minuten ändern das."),
    ("„Vor dem Urlaub muss ich an zehn Stellen denken. Und danach wieder.“",
     "Dafür gibt es unseren Urlaubs-Service. Eine Nachricht, und wir stellen Website, Google-Profil, Doctolib und Telefonansage um und danach wieder zurück."),
], 1):
    neu("hbpk01", f"appk{n:02d}", "appgrd", properties={"zitat": z, "copy": c})

# 3 Leistungen
neu("hblsec", "aplsec", 0)
neu("hblcon", "aplcon", "aplsec")
neu("hblhed", "aplhed", "aplcon")
text("hbleye", "apleye", "aplhed", "Was wir für Ihre Praxis übernehmen")
text("hblh20", "aplh20", "aplhed", "Vom ersten Klick bis zur Telefonansage.")
text("hblcpy", "aplcpy", "aplhed", "Telefon, Termine und Website hängen in einer Praxis zusammen. Wir richten sie gemeinsam ein, damit alle Wege beim selben Kalender ankommen.")

neu("hbfe01", "apfe01", "aplcon", properties={
    "eyebrow": "Telefonie",
    "titel": "Eine Telefonanlage, die vorsortiert.",
    "lead": "Montagmorgen klingelt es ohne Pause, und die Hälfte der Anrufe ist ein Rezeptwunsch. Mit Cloud-Telefonie von Placetel nimmt ein Ansagemenü Rezept- und Überweisungswünsche auf, bevor jemand abhebt. Ihr Team spricht mit den Patientinnen und Patienten, die es wirklich brauchen. Als Placetel-Partner richten wir die Anlage ein und pflegen die Ansagen.",
    "bild": bild(97, "m02-praxis-inhaberin-tresen.jpg"),
    "alt": "Eine Praxisinhaberin lehnt entspannt am Empfangstresen ihrer Praxis.",
})
punkte("apfe01", "apf1", [
    "Ansagemenü für Rezepte, Überweisungen und Termine",
    "Mailbox-Nachrichten als Text per E-Mail",
    "Ansagen für Urlaub, Vertretung und Notdienst",
    "Weiterleitung an Handy oder Vertretungspraxis",
])
slot("apfe01", "7823d9")

neu("hbfe02", "apfe02", "aplcon", properties={
    "eyebrow": "Online-Termine",
    "titel": "Doctolib, sauber angebunden.",
    "lead": "Patientinnen und Patienten buchen, wann es ihnen passt, auch abends und am Wochenende. Wir binden Doctolib in Website und Google-Profil ein und stimmen es mit der Telefonansage ab, damit alle Wege zum selben Kalender führen. Als Doctolib-Partner richten wir es mit Ihnen ein und kümmern uns um Urlaubssperren und Änderungen.",
    "bild": bild(78, "m21-praxis-inhaberin-kalender.jpg"),
    "alt": "Eine Praxisinhaberin blättert mit einem Kaffee in einem Kalender.",
})
punkte("apfe02", "apf2", [
    "Termine buchbar über Website und Google-Profil",
    "Erinnerungen an Patienten, weniger Ausfälle",
    "Sprechzeiten und Urlaubssperren pflegen wir",
    "Telefonansage verweist auf die Online-Buchung",
])
slot("apfe02", "7823d9")

neu("hbfe01", "apfe03", "aplcon", properties={
    "eyebrow": "Website und Google-Profil",
    "titel": "Ihre Praxis, aktuell und gut zu finden.",
    "lead": "Wer eine Ärztin oder einen Arzt sucht, sucht bei Google und in der Nähe. Wir sorgen dafür, dass Sprechzeiten, Leistungen, Team und Anfahrt stimmen, auf der Website und im Google-Unternehmensprofil. Texte, Fotos und Pflege übernehmen wir, Sie geben frei.",
    "bild": {"id": 265, "url": "https://relaunch.digital-avenue.de/wp-content/uploads/2026/12/hf_20261210_110830_f5e9f660-8e60-4ebb-8478-9adb378d8520.jpg", "size": "large"},
    "alt": "Eine Hausärztin sitzt am Schreibtisch ihrer hellen Praxis und schaut lächelnd auf ihren Laptop.",
})
punkte("apfe03", "apf3", [
    "Sprechzeiten, Leistungen und Team immer aktuell",
    "Google-Unternehmensprofil gepflegt, Bewertungen im Blick",
    "Texte und Praxisfotos aus einer Hand",
    "Hosting und E-Mail in Deutschland, Updates ohne Ihr Zutun",
])
slot("apfe03", "7823d9")

# 4 Betreuung: Urlaubs-Service (Concierge mit Component-Standardbild m24)
neu("hbcsec", "apcsec", 0)
neu("hbccon", "apccon", "apcsec")
neu("hbcnc0", "apcnc0", "apccon", properties={
    "eyebrow": "Digital-Concierge",
    "titel": "Der Urlaubs-Service. Unser bestes Beispiel.",
    "copy": "Sie schreiben uns Ihre Urlaubszeiten. Alles Weitere passiert, ohne dass Sie daran denken müssen. So arbeiten wir bei jeder Änderung: Sie melden sie in Ihren Worten, wir setzen sie überall um, wo sie gebraucht wird, und nehmen sie zum vereinbarten Zeitpunkt wieder zurück.",
    "kartelabel": "Nachricht an Digital Avenue",
    "kartetitel": "„Wir sind vom 14. bis 28. Juli im Urlaub, die Vertretung übernimmt die Praxis nebenan.“",
    "kartezeile": "Das ist alles, was Sie schreiben müssen.",
})
for n, t in enumerate([
    "<strong>Zwei Wochen vorher:</strong> Hinweis auf der Website, Vertretung verlinkt, Öffnungszeiten im Google-Profil eingetragen.",
    "<strong>Am letzten Praxistag:</strong> Telefonansage mit Vertretung und Notdienst geschaltet, Doctolib-Zeiten gesperrt.",
    "<strong>Am Tag Ihrer Rückkehr:</strong> Alles zurückgestellt. Sie merken davon nichts, Ihre Patienten auch nicht.",
], 1):
    neu("hbct01", f"apct{n:02d}", "apcnc0", properties={"text": t})
slot("apcnc0", "3856e1")

# 5 Recruiting
neu("hbrsec", "aprsec", 0)
neu("hbrcon", "aprcon", "aprsec")
neu("hbfe04", "apfe04", "aprcon", properties={
    "eyebrow": "Recruiting",
    "titel": "Ein vollständiges Team. Und wieder pünktlich Feierabend.",
    "lead": "Medizinische Fachangestellte suchen mobil und über die Google-Jobsuche, nicht in der Zeitung. Wir bauen Ihre Karriereseite mit echten Einblicken in die Praxis, Stellenanzeigen, die Google als Jobs ausspielt, und einer Bewerbung, die vom Handy in zwei Minuten erledigt ist. Für die Dialyse Güstrow waren so zwei MFA-Stellen nach vier Wochen besetzt.",
    "bild": bild(87, "m12-arzt-feierabend.jpg"),
    "alt": "Ein Arzt schließt am Abend die Glastür seiner Praxis hinter sich.",
})
punkte("apfe04", "apf4", [
    "Karriereseite mit Team, Arbeitszeiten und Konditionen",
    "Stellenanzeigen als Google Jobs",
    "Bewerbung vom Handy, ohne Anschreiben",
])
slot("apfe04", "7823d9")

# 6 Aus einer Hand: vier Kacheln (Raster wie Startseite, Klasse „tiles“)
neu("hbpsec", "apasec", 0, settings={"_cssId": "aus-einer-hand", "_background": {"color": {"raw": "var(--da-bg-alt)"}}}, label="Aus einer Hand")
neu("hbpcon", "apacon", "apasec")
neu("hbphed", "apahed", "apacon")
text("hbpeye", "apaeye", "apahed", "Alles aus einer Hand")
text("hbph20", "apah20", "apahed", "Was sonst noch dazugehört.")
neu("hbpgrd", "apagrd", "apacon", settings={"_cssGlobalClasses": ["2db01f"]}, label="Kacheln")
for n, (var, lab, tit, cop, lt, url) in enumerate([
    ("cream", "Foto, Video &amp; Text", "Bilder und Texte, die nach Ihrer Praxis aussehen.",
     "Praxisfotos, ein kurzer Film über Ihr Team oder neue Texte für die Website: vom Konzept bis zur Veröffentlichung.",
     "Mehr erfahren", "/leistungen/foto-video-text/"),
    ("teal", "Infrastruktur &amp; Prozesse", "Hosting und E-Mail in Deutschland.",
     "Datenschutzkonformes Hosting, verschlüsselte Postfächer, geprüfte Backups und Updates, um die Sie sich nicht kümmern müssen.",
     "Mehr erfahren", "/leistungen/infrastruktur-prozesse/"),
    ("sand", "Digital-Concierge", "Ein Ansprechpartner für alles Digitale.",
     "Sie melden, was sich ändert. Wir setzen es überall um, wo es nötig ist, und denken an die Folgeschritte.",
     "Mehr erfahren", "/leistungen/digital-concierge/"),
    ("deep", "Partner", "Doctolib und Placetel aus erster Hand.",
     "Als Partner richten wir Termine und Telefonie ein und bleiben Ihr Ansprechpartner, wenn etwas klemmt.",
     "Unsere Partner", "/partner/"),
], 1):
    e = {"id": f"apak{n:02d}", "name": "div", "cid": "c3c53b", "parent": "apagrd", "children": [], "settings": [],
         "properties": {"variante": var, "label": lab, "titel": tit, "copy": cop, "linktext": lt,
                        "link": {"type": "external", "url": url}}}
    OUT.append(e)
    next(x for x in OUT if x["id"] == "apagrd")["children"].append(e["id"])

# 7 Referenzen
neu("hbfsec", "apfsec", 0, settings={"_background": None})
neu("hbfcon", "apfcon", "apfsec")
neu("hbfhed", "apfhed", "apfcon")
text("hbfeye", "apfeye", "apfhed", "Aus unserer Arbeit")
text("hbfh20", "apfh20", "apfhed", "Praxen, die wir betreuen.")
neu("hbfgrd", "apfgrd", "apfcon")
neu("hbrf01", "aprf01", "apfgrd")
neu("hbrf02", "aprf02", "apfgrd")
neu("hbrf03", "aprf03", "apfgrd")

# 8 Digital-Check
neu("hbdsec", "apdsec", 0)
neu("hbdcon", "apdcon", "apdsec")
neu("hbchk0", "apchk0", "apdcon", properties={
    "copy": "Wir sehen uns an, wie Ihre Praxis heute erreichbar ist: am Telefon, online und bei Google. Sie bekommen eine kurze, verständliche Einschätzung, keine Verkaufspräsentation.",
    "schritt2": "<strong>Wir schauen vorab hin.</strong> Google-Profil, Website und Telefonansage prüfen wir schon vor dem Gespräch.",
})
punkte("apchk0", "apck", [
    "Telefon: Erreichbarkeit, Ansagen, Rezeptwege",
    "Termine: Doctolib, Website und Google-Profil",
    "Website: Sprechzeiten, Leistungen, Anfahrt",
    "Google-Unternehmensprofil und Bewertungen",
    "Karriereseite und Stellenanzeigen",
])
slot("apchk0", "17e049")

# 9 FAQ
neu("hbqsec", "apqsec", 0, settings={"_background": {"color": {"raw": "var(--da-bg-alt)"}}})
neu("hbqcon", "apqcon", "apqsec")
neu("hbqhed", "apqhed", "apqcon")
text("hbqeye", "apqeye", "apqhed", "Häufige Fragen")
text("hbqh20", "apqh20", "apqhed", "Was Praxen uns vorab fragen.")
neu("hbfaq0", "apfaq0", "apqcon")
FAQ = [
    ("Müssen wir unsere bestehende Website aufgeben?",
     "Nein. Wir schauen im Digital-Check, was Ihre Seite kann und was ihr fehlt. Oft reicht es, sie zu übernehmen, zu aktualisieren und ab dann zu pflegen. Ein Neubau ist nur dann sinnvoll, wenn er sich für Sie rechnet."),
    ("Wir nutzen bereits Doctolib. Was ändert sich?",
     "Dann verbinden wir es sauber mit Website, Google-Profil und Telefonansage, sodass alle Wege zum selben Kalender führen. Und wir kümmern uns um Urlaubssperren und Änderungen, damit Sie das nicht selbst tun müssen."),
    ("Wir haben schon eine Telefonanlage. Müssen wir wechseln?",
     "Nicht unbedingt. Im Digital-Check sehen wir uns an, was Ihre Anlage kann. Fehlt etwas Wichtiges wie ein Ansagemenü für Rezepte oder die Weiterleitung an die Vertretung, schlagen wir den Wechsel zu Placetel vor und begleiten ihn."),
    ("Wie sieht es mit Datenschutz und Schweigepflicht aus?",
     "Hosting und E-Mail laufen bei Partnern mit Rechenzentren in Deutschland. Wir schließen mit Ihnen einen Vertrag zur Auftragsverarbeitung und dokumentieren, wer worauf Zugriff hat. Patientendaten gehören nicht in ein Kontaktformular; darauf weist Ihre Website hin."),
    ("Wie schnell bringt eine Karriereseite Bewerbungen?",
     "Das hängt von Region und Stelle ab. Entscheidend ist, dass die Seite bei Google für die Stelle an Ihrem Ort gefunden wird, die Stellen als Google Jobs erscheinen und die Bewerbung vom Handy in zwei Minuten geht. Bei der Dialyse Güstrow waren zwei MFA-Stellen nach vier Wochen besetzt."),
    ("Was kostet die laufende Betreuung?",
     "Sie erhalten einen festen monatlichen Preis für den vereinbarten Umfang. Einrichtung, größere Zusatzarbeiten und Fremdkosten wie Lizenzen werden getrennt ausgewiesen. Im Digital-Check klären wir zuerst, welche Aufgaben tatsächlich zu Ihrer Praxis passen."),
    ("Ist mit der Rückmeldung schon alles erledigt?",
     S["hbqa08"]["settings"]["text"]),
]
for n, (q, a) in enumerate(FAQ, 1):
    neu("hbqi01", f"apqi{n:02d}", "apfaq0", label=f"Frage {n}")
    neu("hbqt01", f"apqt{n:02d}", f"apqi{n:02d}")
    text("hbqq01", f"apqq{n:02d}", f"apqt{n:02d}", q)
    neu("hbqo01", f"apqo{n:02d}", f"apqt{n:02d}")
    neu("hbqc01", f"apqc{n:02d}", f"apqi{n:02d}")
    text("hbqa01", f"apqa{n:02d}", f"apqc{n:02d}", a)

# 10 Kontakt mit dem Praxis-Formular (Template 165)
neu("hbksec", "apksec", 0)
neu("hbkcon", "apkcon", "apksec")
neu("hbkgrd", "apkgrd", "apkcon")
neu("hbktxt", "apktxt", "apkgrd")
text("hbkeye", "apkeye", "apktxt", "Kontakt")
text("hbkh20", "apkh20", "apktxt", "Lassen Sie uns über Ihre Praxis sprechen.")
text("hbkcpy", "apkcpy", "apktxt", "In einem kurzen Gespräch sehen wir uns an, wie Ihre Praxis heute erreichbar ist und wo Ihr Team die meiste Zeit verliert. Danach wissen Sie, was sich lohnt und was nicht.")
neu("hbkdir", "apkdir", "apktxt")
neu("hbkcrd", "apkcrd", "apkgrd")
text("hbkh30", "apkh30", "apkcrd", "Was möchten Sie verbessern?")
neu("hbkfrm", "apkfrm", "apkcrd", settings={"template": "165", "noRoot": True})

# None in settings-Patches entfernt Schlüssel
for e in OUT:
    if isinstance(e.get("settings"), dict):
        e["settings"] = {k: v for k, v in e["settings"].items() if v is not None}
ids = [e["id"] for e in OUT]
assert len(ids) == len(set(ids)) and all(len(i) == 6 for i in ids), "IDs nicht eindeutig oder nicht 6 Zeichen"
json.dump({"postId": 163, "elements": OUT}, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(len(OUT), "Elemente")
