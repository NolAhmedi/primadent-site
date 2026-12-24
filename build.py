#!/usr/bin/env python3
"""Builds the static site into dist/. Standard library only."""
import json
import shutil
from html import escape
from pathlib import Path
from urllib.parse import quote

from content import AFTERCARE, CLINIC, GALLERY, PATHS, REDIRECTS, SERVICES, TEAM

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
LANGS = ("sq", "en")

T = {  # key: (Albanian, English)
    "home": ("Ballina", "Home"), "services": ("Shërbimet", "Services"), "team": ("Ekipi", "Team"),
    "gallery": ("Galeria", "Gallery"), "contact": ("Kontakti", "Contact"),
    "booking": ("Cakto termin", "Book a visit"), "aftercare": ("Këshilla pas kirurgjisë", "Aftercare"),
    "privacy": ("Privatësia", "Privacy"), "skip": ("Kalo te përmbajtja", "Skip to content"),
    "menu": ("Menyja", "Menu"), "call": ("Telefono", "Call"), "hours": ("Orari", "Opening hours"),
    "address": ("Adresa", "Address"), "map": ("Hap në hartë", "Open in Maps"),
    "closed": ("Mbyllur", "Closed"), "urgent": ("Rast urgjent?", "Dental emergency?"),
    "urgent_text": ("Na telefononi. Për rrezik për jetën, p.sh. vështirësi në frymëmarrje, ënjtje që përhapet ose gjakderdhje që nuk ndalet, telefononi 112 ose shkoni në urgjencë.",
                    "Call us. If life may be at risk, for example trouble breathing, spreading swelling or bleeding that will not stop, call 112 or go to an emergency department."),
}
DAYS = {"sq": ["E diel", "E hënë", "E martë", "E mërkurë", "E enjte", "E premte", "E shtunë"],
        "en": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]}
JS_TEXT = {
    "sq": {"open": "Hapur tani deri në {t}", "shut": "Mbyllur tani", "choose": "Zgjidhni orën", "datefirst": "Së pari zgjidhni datën",
           "none": "Nuk ka mbetur orar pune për këtë datë", "zone": "ora e Prishtinës",
           "openwa": "Hap WhatsApp", "openmail": "Hap email-in", "sunday": "Të dielën klinika është e mbyllur.",
           "past": "Zgjidhni një datë nga sot e tutje.", "phone": "Shkruani një numër telefoni të vlefshëm.",
           "hello": "Përshëndetje PrimaDent, dëshiroj të caktoj një termin.", "subject": "Kërkesë për termin",
           "name": "Emri", "tel": "Telefoni", "doctor": "Mjeku", "service": "Shërbimi", "date": "Data",
           "time": "Ora", "sent": "Kërkesa nuk është dërguar ende: dërgojeni mesazhin në WhatsApp ose email. Nëse nuk u hap asgjë, përdorni butonin më poshtë, kopjoni mesazhin ose na telefononi. Termini vlen vetëm pasi ta konfirmojë klinika.",
           "copied": "U kopjua.", "copyfail": "Zgjidhni tekstin dhe kopjojeni."},
    "en": {"open": "Open now until {t}", "shut": "Closed now", "choose": "Choose a time", "datefirst": "Choose a date first",
           "none": "No opening hours left on this date", "zone": "Prishtina time",
           "openwa": "Open WhatsApp", "openmail": "Open email", "sunday": "The clinic is closed on Sundays.",
           "past": "Choose today or a later date.", "phone": "Enter a valid phone number.",
           "hello": "Hello PrimaDent, I would like to book an appointment.", "subject": "Appointment request",
           "name": "Name", "tel": "Phone", "doctor": "Dentist", "service": "Treatment", "date": "Date",
           "time": "Time", "sent": "Your request is not sent yet: send the message in WhatsApp or email. If nothing opened, use the button below, copy the message or call us. Your appointment is only booked once the clinic confirms it.",
           "copied": "Copied.", "copyfail": "Select the text and copy it."},
}


def phone(number):
    n = number[4:]
    return f"+383 {n[:2]} {n[2:5]} {n[5:]}"


def tel_link(number, css=""):
    return f'<a class="{css}" href="tel:{number}">{phone(number)}</a>'


def url(key, lang):
    return PATHS[key][LANGS.index(lang)]


def hours_table(lang, i):
    rows = []
    for day in (1, 2, 3, 4, 5, 6, 0):
        h = CLINIC["hours"].get(day)
        rows.append(f"<tr data-day={day}><th scope=row>{DAYS[lang][day]}</th><td>{'–'.join(h) if h else T['closed'][i]}</td></tr>")
    return f"<table class=hours>{''.join(rows)}</table>"


def opening_summary(i):
    runs = []  # [first day, last day, hours] for consecutive days with equal hours
    for day in range(1, 8):
        h = CLINIC["hours"].get(day % 7)
        if not h:
            continue
        if runs and runs[-1][1] == day - 1 and runs[-1][2] == h:
            runs[-1][1] = day
        else:
            runs.append([day, day, h])
    parts = []
    for first, last, h in runs:
        names = [DAYS[("sq", "en")[i]][d % 7] for d in (first, last)]
        if i == 0:
            names = [n[0].lower() + n[1:] for n in names]
        else:
            names = [n[:3] for n in names]
        label = names[0] if first == last else "–".join(names)
        parts.append(f"{label} {'–'.join(h)}")
    text = ", ".join(parts)
    return text[:1].upper() + text[1:]


def address():
    return f"{CLINIC['street']}, {CLINIC['postcode']} {CLINIC['city']}"


def map_link(i):
    q = quote(f"PrimaDent, {address()}, Kosovo")
    return f'<a href="https://www.google.com/maps/search/?api=1&query={q}" rel=noopener target=_blank>{T["map"][i]}</a>'


def img(name, alt, css="", eager=False):
    loading = 'fetchpriority=high' if eager else 'loading=lazy decoding=async'
    return f'<img class="{css}" src="/img/{name}" alt="{escape(alt)}" {loading}>'


def pagehead(title, intro, photo=None):
    picture = img(photo, "", "pagehead-photo", eager=True) if photo else ""
    return f'<section class="pagehead{" has-photo" if photo else ""}">{picture}<div class=wrap><h1>{title}</h1><p class=lead>{intro}</p></div></section>'


def contact_block(lang, i, level=3):
    phones = "<br>".join(tel_link(p) for p in CLINIC["phones"])
    h = f"h{level}"
    return f"""<div class="grid three">
<div class=card><{h}>{T['address'][i]}</{h}><p>{escape(address())}</p><p>{map_link(i)}</p></div>
<div class=card><{h}>{T['call'][i]}</{h}><p>{phones}</p><p><a href="mailto:{CLINIC['email']}">{CLINIC['email']}</a></p></div>
<div class=card><{h}>{T['hours'][i]}</{h}>{hours_table(lang, i)}</div></div>"""


def cta(lang, i):
    return f'<p class=actions><a class=btn href="{url("booking", lang)}">{T["booking"][i]}</a> {tel_link(CLINIC["phones"][0], "btn ghost")}</p>'


def urgent(i):
    return f'<aside class=urgent><strong>{T["urgent"][i]}</strong> {T["urgent_text"][i]} {tel_link(CLINIC["phones"][0])}</aside>'


def page_home(lang, i):
    title = ("Klinikë stomatologjike në Prishtinë", "Dental clinic in Prishtina")[i]
    lead = ("Implante, estetikë, ortodonci dhe kujdes për gjithë familjen, me specialistë të protetikës dhe kirurgjisë orale.",
            "Implants, cosmetic dentistry, orthodontics and family care, with specialists in prosthodontics and oral surgery.")[i]
    headline = f'<img src=/img/logo-light.png alt="PrimaDent" width=558 height=182> <span>{title}</span>'
    services = "".join(
        f'<li><a href="{url("services", lang)}#{sid}"><h3>{t[i]}</h3><p>{s[i]}</p></a></li>'
        for sid, t, s, _ in SERVICES)
    tech = "".join(f"<div><dt>{n[i]}</dt><dd>{d[i]}</dd></div>" for n, d in (
        (("Kurorë CEREC në një vizitë", "Single-visit CEREC crowns"),
         ("Kurora dizajnohet, frezohet dhe vendoset brenda një vizite, kur rasti e lejon.", "A crown designed, milled and fitted in one visit, where your case allows.")),
        (("Skanim 3D CBCT", "3D CBCT imaging"),
         ("Pamje tredimensionale e nofullës për planifikimin e implanteve dhe kirurgjisë.", "A three-dimensional view of the jaw for planning implants and surgery.")),
        (("Digital Smile Design", "Digital Smile Design"),
         ("Shikoni formën e planifikuar të buzëqeshjes para se të fillojë trajtimi.", "See the planned shape of your smile before treatment starts.")),
        (("Sedacion me oksid azoti", "Nitrous oxide sedation"),
         ("Sedacion i vetëdijshëm për fëmijë dhe pacientë me ankth.", "Conscious sedation for children and anxious patients.")),
    ))
    team = "".join(
        f"<li>{img(d['img'], '')}<h3>{d['name']}</h3><p>{d['role'][i]}</p></li>" for d in TEAM)
    welcome = (("Mirë se vini në PrimaDent", "Ofrojmë stomatologji parandaluese dhe terapeutike me teknika dhe pajisje bashkëkohore, në një ambient profesional dhe relaksues. Çdo rast trajtohet me vëmendje të veçantë."),
               ("Welcome to PrimaDent", "We provide preventive and therapeutic dentistry with contemporary techniques and equipment, in a professional and relaxing environment. Every case gets individual attention."))[i]
    opening = opening_summary(i)
    return title, lead, f"""<section class=hero><picture><source media="(max-width: 700px)" srcset="/img/hero-small.jpg">{img('hero.jpg', ('Recepsioni i PrimaDent me banak onyx të ndriçuar', 'PrimaDent reception with its backlit onyx desk')[i], eager=True)}</picture>
<div class="wrap hero-copy"><h1>{headline}</h1><p class=lead>{lead}</p>{cta(lang, i)}</div>
<div class="wrap visitbar"><p class=status id=open-status hidden></p><p>{opening}</p><p>{map_link(i)}</p></div></section>

<section class="dark tech"><div class="wrap split"><div><h2>{('Teknologjia brenda klinikës', 'Technology under one roof')[i]}</h2><dl>{tech}</dl></div>
<figure class=frame>{img('lab.jpg', ('Stacioni digjital me skanim të dhëmbit', 'Digital workstation showing a tooth scan')[i])}</figure></div></section>

<section class="wrap offer"><figure class="frame offer-head">{img('care.jpg', ('Stomatologe duke trajtuar një pacient', 'A dentist treating a patient')[i])}
<figcaption><h2>{T['services'][i]}</h2><p>{('Nga kontrolli rutinë deri te implantet dhe kirurgjia orale.', 'From routine check-ups to implants and oral surgery.')[i]}</p></figcaption></figure><ul class=index>{services}</ul></section>

<section class=band>{img('onyx.jpg', '')}<div class=wrap><div><h2>{welcome[0]}</h2><p>{welcome[1]}</p><p><a class="btn light" href="{url('gallery', lang)}">{('Shikoni klinikën', 'See the clinic')[i]}</a></p></div></div></section>

<section class="wrap people"><h2>{('Njihuni me ekipin', 'Meet the team')[i]}</h2><ul>{team}</ul><p><a href="{url('team', lang)}">{('Më shumë për ekipin', 'More about the team')[i]}</a></p></section>

<section class="dark visit"><div class=wrap><h2>{('Na vizitoni', 'Visit us')[i]}</h2>{contact_block(lang, i)}{cta(lang, i)}{urgent(i)}</div></section>"""


def page_services(lang, i):
    blocks = "".join(
        f'<article class=service id={sid}><div><h2>{t[i]}</h2><p>{s[i]}</p></div><div><ul>{"".join(f"<li>{x[i]}</li>" for x in items)}</ul>'
        f'<a href="{url("booking", lang)}?service={sid}" aria-label="{T["booking"][i]}: {t[i]}">{T["booking"][i]}</a></div></article>'
        for sid, t, s, items in SERVICES)
    note = ("Trajtimi i përshtatshëm vendoset vetëm pas ekzaminimit nga stomatologu.",
            "Which treatment suits you can only be decided after an examination by a dentist.")[i]
    jump = "".join(f"<li><a href='#{sid}'>{t[i]}</a></li>" for sid, t, _, _ in SERVICES)
    return T["services"][i], note, f"{pagehead(T['services'][i], note, 'care.jpg')}<section class=wrap><nav aria-label='{T['services'][i]}'><ul class=jump>{jump}</ul></nav>{blocks}{cta(lang, i)}</section>"


def page_team(lang, i):
    cards = ""
    for d in TEAM:
        bio = "".join(f"<li>{x}</li>" for x in d.get("bio", ((), ()))[i])
        cards += f"<article class=doctor>{img(d['img'], d['name'])}<h2>{d['name']}</h2><p>{d['role'][i]}</p>{f'<ul>{bio}</ul>' if bio else ''}</article>"
    intro = ("Stomatologë dhe specialistë nën një çati.", "Dentists and specialists under one roof.")[i]
    return T["team"][i], intro, f"{pagehead(T['team'][i], intro)}<section class=wrap><div class='grid four'>{cards}</div>{img('team.jpg', ('Ekipi i PrimaDent', 'The PrimaDent team')[i], 'wide')}{cta(lang, i)}</section>"


def page_gallery(lang, i):
    figs = "".join(f"<figure><a href='/img/{f}'>{img(f, c[i])}</a><figcaption>{c[i]}</figcaption></figure>" for f, c in GALLERY)
    intro = ("Shikoni klinikën nga brenda.", "A look inside the clinic.")[i]
    labels = " ".join(f'data-{k}="{v[i]}"' for k, v in (
        ("close", ("Mbyll", "Close")), ("prev", ("Mëparshme", "Previous")), ("next", ("Tjetra", "Next"))))
    return T["gallery"][i], intro, f"{pagehead(T['gallery'][i], intro)}<section class=wrap><div class=mosaic id=gallery {labels}>{figs}</div>{cta(lang, i)}</section>"


def page_booking(lang, i):
    title = T["booking"][i]
    intro = ("Dërgoni kërkesën me WhatsApp ose email. Termini vlen vetëm pasi ta konfirmojë klinika.",
             "Send your request by WhatsApp or email. It is only booked once the clinic confirms it.")[i]
    lbl = JS_TEXT[lang]
    doctors = f"<option value=''>{('Pa preferencë', 'No preference')[i]}</option>" + "".join(f"<option>{d['name']}</option>" for d in TEAM)
    services = f"<option value=''>{('Kontroll / nuk e di', 'Check-up / not sure')[i]}</option>" + "".join(
        f"<option data-id={sid}>{t[i]}</option>" for sid, t, _, _ in SERVICES)
    wa = f"<button class=btn type=submit value=whatsapp>{('Dërgo me WhatsApp', 'Send by WhatsApp')[i]}</button>" if CLINIC["whatsapp"] else ""
    return title, intro, f"""{pagehead(title, intro)}<section class="wrap booking"><div>
<noscript><p class=urgent>{('Ju lutemi na telefononi:', 'Please call us:')[i]} {tel_link(CLINIC['phones'][0])}</p></noscript>
<form id=booking class=card hidden>
<label>{lbl['name']} *<input name=name required autocomplete=name maxlength=80></label>
<label>{lbl['tel']} *<input name=tel type=tel required autocomplete=tel maxlength=25></label>
<label>{lbl['service']}<select name=service>{services}</select></label>
<label>{lbl['doctor']}<select name=doctor>{doctors}</select></label>
<div class=pair><label>{lbl['date']} *<input name=date type=date required></label>
<label>{('Ora e preferuar (ora e Prishtinës)', 'Preferred time (Prishtina time)')[i]} *<select name=time required></select></label></div>
<label class=check><input type=checkbox required> <span>{('Pranoj që këto të dhëna, përfshirë shërbimin e zgjedhur, t’i dërgohen klinikës përmes WhatsApp (Meta) ose ofruesit tim të email-it.', 'I agree to send these details, including the treatment I chose, to the clinic through WhatsApp (Meta) or my email provider.')[i]} <a href="{url('privacy', lang)}">{T['privacy'][i]}</a></span></label>
<p class=actions>{wa}<button class="btn ghost" type=submit value=email>{('Dërgo me email', 'Send by email')[i]}</button></p>
<div id=result hidden role=status><p></p><p><a class=btn id=send-link target=_blank rel=noopener></a></p><textarea readonly rows=8 aria-label="{('Mesazhi', 'Message')[i]}"></textarea>
<button class="btn ghost" type=button id=copy>{('Kopjo mesazhin', 'Copy message')[i]}</button></div>
</form>{urgent(i)}</div>
<aside class=aside>{img('doors.jpg', ('Korridori i klinikës', 'The clinic hallway')[i])}<h2>{T['hours'][i]}</h2>{hours_table(lang, i)}<p>{escape(address())}<br>{map_link(i)}</p></aside></section>"""


def page_contact(lang, i):
    social = f"<p><a href='{CLINIC['facebook']}' rel=noopener>Facebook</a> · <a href='{CLINIC['instagram']}' rel=noopener>Instagram</a></p>"
    return T["contact"][i], address(), f"{pagehead(T['contact'][i], address(), 'hall.jpg')}<section class=wrap>{contact_block(lang, i, level=2)}{social}{urgent(i)}{cta(lang, i)}</section>"


def page_aftercare(lang, i):
    title = ("Këshilla pas ndërhyrjeve kirurgjikale parodontale", "Care after gum surgery")[i]
    intro = ("Lexojini me kujdes. Udhëzimet e stomatologut tuaj kanë përparësi.",
             "Please read carefully. Your own dentist's instructions come first.")[i]
    body = "".join(f"<h2>{h[i]}</h2><p>{p[i]}</p>" for h, p in AFTERCARE)
    return title, intro, f"{pagehead(title, intro)}<article class='wrap narrow'>{body}{urgent(i)}</article>"


def page_privacy(lang, i):
    title = T["privacy"][i]
    mail = f"<a href='mailto:{CLINIC['email']}'>{CLINIC['email']}</a>"
    sections = [
        (("Kush jemi", "Who we are"), (f"PrimaDent, {address()}. Kontakti: {mail}.", f"PrimaDent, {address()}. Contact: {mail}.")),
        (("Forma e termineve", "Appointment form"),
         ("Kjo faqe nuk i ruan dhe nuk i dërgon të dhënat e formës në serverin e saj. Ajo përgatit një mesazh që ju vetë e dërgoni me WhatsApp (Meta) ose email; ato shërbime i përpunojnë sipas politikave të tyre. Mos shkruani histori mjekësore në mesazh.",
          "This website does not store the form or send it to its own server. It prepares a message that you send yourself by WhatsApp (Meta) or email; those services process it under their own policies. Please do not include medical history.")),
        (("Cookies dhe analitika", "Cookies and analytics"),
         ("Nuk përdorim cookies, reklama apo analitikë. Ofruesi i hostimit mund të ruajë regjistra teknikë, si adresa IP.",
          "We use no cookies, advertising or analytics. The hosting provider may keep technical logs, such as IP addresses.")),
        (("Të drejtat tuaja", "Your rights"),
         ("Sipas Ligjit Nr. 06/L-082 për Mbrojtjen e të Dhënave Personale, mund të kërkoni qasje, korrigjim ose fshirje të të dhënave tuaja, dhe të ankoheni te Agjencia për Informim dhe Privatësi.",
          "Under Law No. 06/L-082 on Protection of Personal Data you may ask to access, correct or delete your data, and you may complain to the Information and Privacy Agency.")),
    ]
    body = "".join(f"<h2>{h[i]}</h2><p>{p[i]}</p>" for h, p in sections)
    intro = ("Si trajtohen të dhënat tuaja.", "How your data is handled.")[i]
    return title, title, f"{pagehead(title, intro)}<article class='wrap narrow'>{body}</article>"


PAGES = {"home": page_home, "services": page_services, "team": page_team, "gallery": page_gallery,
         "booking": page_booking, "contact": page_contact, "aftercare": page_aftercare, "privacy": page_privacy}


def layout(key, lang, title, description, body):
    i = LANGS.index(lang)
    other = LANGS[1 - i]
    d = CLINIC["domain"]
    canonical = d + url(key, lang) if key else d + "/"
    nav = "".join(
        f'<a href="{url(k, lang)}"{" aria-current=page" if k == key else ""}{" class=btn" if k == "booking" else ""}>{T[k][i]}</a>'
        for k in ("services", "team", "gallery", "contact", "booking"))
    schema = {
        "@context": "https://schema.org", "@type": "Dentist", "name": CLINIC["name"], "url": d + "/",
        "image": d + "/img/hero.jpg", "telephone": CLINIC["phones"][0], "email": CLINIC["email"],
        "address": {"@type": "PostalAddress", "streetAddress": CLINIC["street"], "addressLocality": CLINIC["city"],
                    "postalCode": CLINIC["postcode"], "addressCountry": "XK"},
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": DAYS["en"][n], "opens": h[0], "closes": h[1]}
            for n, h in CLINIC["hours"].items()],
        "sameAs": [CLINIC["facebook"], CLINIC["instagram"]],
    }
    config = {"hours": CLINIC["hours"], "whatsapp": CLINIC["whatsapp"], "email": CLINIC["email"], "text": JS_TEXT[lang]}
    seo = '<meta name=robots content=noindex>' if not key else f"""<link rel=canonical href="{canonical}">
<link rel=alternate hreflang=sq href="{d + url(key, 'sq')}"><link rel=alternate hreflang=en href="{d + url(key, 'en')}">
<link rel=alternate hreflang=x-default href="{d + url(key, 'sq')}">"""
    return f"""<!doctype html>
<html lang={lang}><head><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>{escape(title)} | PrimaDent</title><meta name=description content="{escape(description)}">
{seo}<meta property=og:title content="{escape(title)} | PrimaDent"><meta property=og:image content="{d}/img/hero.jpg">
<meta property=og:url content="{canonical}"><meta property=og:type content=website>
<meta name=theme-color content="#0d1233">
<link rel=preload href=/fonts/bodoni-moda-500-latin.woff2 as=font type=font/woff2 crossorigin>
<link rel=preload href=/fonts/figtree-latin.woff2 as=font type=font/woff2 crossorigin>
<link rel=icon href=/img/icon.png><link rel=stylesheet href=/style.css>
<script type=application/ld+json>{json.dumps(schema, ensure_ascii=False)}</script></head>
<body><a class=skip href=#main>{T['skip'][i]}</a>
<header><div class="wrap bar"><a class=logo href="{url('home', lang)}"><img src=/img/logo.png alt="PrimaDent" width=150 height=65></a>
<button id=menu aria-expanded=false aria-controls=nav hidden><svg width=18 height=18 viewBox="0 0 18 18" aria-hidden=true><path d="M2 4h14M2 9h14M2 14h14" stroke=currentColor stroke-width=2 stroke-linecap=round /></svg> {T['menu'][i]}</button>
<nav id=nav>{nav}<a href="{url(key or 'home', other)}" lang={other} hreflang={other}>{'English' if other == 'en' else 'Shqip'}</a></nav></div></header>
<main id=main>{body}</main>
<footer><div class=wrap><div><p class=wordmark>PrimaDent</p><p>{escape(address())}<br>{map_link(i)}</p></div>
<div><p>{'<br>'.join(tel_link(p) for p in CLINIC['phones'])}<br><a href="mailto:{CLINIC['email']}">{CLINIC['email']}</a></p></div>
<div><p><a href="{url('booking', lang)}">{T['booking'][i]}</a><br><a href="{url('aftercare', lang)}">{T['aftercare'][i]}</a><br><a href="{url('privacy', lang)}">{T['privacy'][i]}</a></p></div>
<div><p><a href="{CLINIC['facebook']}" rel=noopener>Facebook</a><br><a href="{CLINIC['instagram']}" rel=noopener>Instagram</a></p></div>
<p class=legal>© PrimaDent</p></div></footer>
<div class=mobilebar>{tel_link(CLINIC['phones'][0], 'btn ghost')}<a class=btn href="{url('booking', lang)}">{T['booking'][i]}</a></div>
<script type=application/json id=config>{json.dumps(config, ensure_ascii=False)}</script><script src=/app.js defer></script></body></html>
"""


def write(path, text):
    target = DIST / path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def build():
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(ROOT / "src", DIST)
    d = CLINIC["domain"]
    urls = []
    for key, render in PAGES.items():
        for i, lang in enumerate(LANGS):
            write(url(key, lang) + "index.html", layout(key, lang, *render(lang, i)))
            urls.append(d + url(key, lang))
    write("404.html", layout(None, "sq", "Faqja nuk u gjet", "404",
          "<section class='wrap narrow'><h1>Faqja nuk u gjet / Page not found</h1>"
          "<p><a class=btn href=/>Ballina</a> <a class='btn ghost' href=/en/>Home</a></p></section>"))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {d}/sitemap.xml\n")
    # _redirects and _headers are read by Netlify and Cloudflare Pages.
    write("_redirects", "".join(f"{a} {b} 301\n" for a, b in REDIRECTS.items()))
    write("_headers", """/*
  Content-Security-Policy: default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000
""")


if __name__ == "__main__":
    build()
    print("Built", sum(1 for _ in DIST.rglob("*.html")), "pages in", DIST)
