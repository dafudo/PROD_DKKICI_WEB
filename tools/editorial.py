"""Bilingual static editorial layouts. Keep navigation, imagery and links usable without JS."""
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT/'data/site.json').read_text())
PHOTOS = json.loads((ROOT/'data/gallery.json').read_text())
WORKS = json.loads((ROOT/'data/publications.json').read_text())


def once(pattern, source, replacement):
    result, count = re.subn(pattern, lambda _: replacement, source, count=1, flags=re.S)
    if not count:
        raise ValueError('Missing editorial element ' + pattern)
    return result


def front(source, pl, pre, name):
    title = name.split()[-1]
    bio = re.search(r'class="hero-intro reveal"><p>(.*?)</p>',source,re.S)[1]
    proof = re.search(r'<section class="p-home-evidence".*?</section>',source,re.S)[0]
    proof = proof.replace('2013—','Od 2013' if pl else 'Since 2013').replace('pozytywna ocena odpowiedniości','Pozytywna ocena NDIS Commission')
    role = 'Psychoterapeuta, autor i edukator' if pl else 'Psychotherapist, author and educator'
    label = 'Doświadczenie' if pl else 'Professional record'
    proof = proof.replace('<div class="container p-home-evidence__inner">',f'<h2 class="folio">{label}</h2><div class="p-home-evidence__inner">')
    lead = f'''<section class="front" aria-labelledby="hero-title"><div class="container">
    <div class="folio mast-line"><span>{role}</span><span>Mackay, Queensland · Australia</span></div>
    <h1 id="hero-title"><span>Dawid Karol</span> <em>{title}</em></h1>
    <div class="front-grid">
    <div class="front-intro"><p>{bio}</p><a class="pen" href="#about">{'O mnie' if pl else 'About me'} <span>↓</span></a></div>
    <figure class="portrait"><picture><source type="image/webp" srcset="{pre}assets/portraits/dawid-square.webp"><img src="{pre}assets/DawidKolodziej.png" alt="{name}" width="1200" height="1200" fetchpriority="high"></picture></figure>
    {proof}</div></div></section>'''
    source = once(r'<section class="hero".*?</section>\s*<section class="p-home-evidence".*?</section>',source,lead)
    source = re.sub(r'<div class="modal" data-film-modal.*?(?=<footer)', '', source, flags=re.S)
    sections = {k:re.search(r'<section [^>]*id="'+k+r'"[^>]*>.*?</section>',source,re.S)[0]
                for k in ['selected','about','media-highlight','journey','projects','gallery-highlight','contact']}
    sections['about'] = sections['about'].replace('02 /','01 /')
    selected = sections['selected'].replace('01 —','02 /')
    selected = re.sub(r'<span class="section-index">.*?</span>','',selected)
    sections['selected'] = selected
    sections['media-highlight'] = sections['media-highlight'].replace('04 /','03 /')
    sections['journey'] = sections['journey'].replace('05 /','04 /')
    sections['projects'] = sections['projects'].replace('06 /','05 /')
    sections['gallery-highlight'] = re.sub('<img [^>]*?16.webp"[^>]*>',f'<img loading="lazy" src="{pre}assets/gallery/21.webp" alt="{"Prezentacja podczas konferencji" if pl else "Conference presentation"}">',sections['gallery-highlight'].replace('07 /','06 /'))
    contact = 'Napisz do mnie' if pl else 'Get in touch'
    text = ('W sprawie konsultacji online, szkoleń, wywiadów lub współpracy wydawniczej skontaktuj się ze mną bezpośrednio.' if pl else
            'For online consultations, training, interviews or publishing enquiries, contact me directly.')
    sections['contact'] = f'''<section id="contact"><div class="container"><h2>{contact}</h2><div><p>{text}</p>
    <a class="pen" href="mailto:{SITE['email']}">{SITE['email']} <span>↗</span></a></div></div></section>'''
    body = ''.join(sections[k] for k in ('about','selected','media-highlight','journey','projects','gallery-highlight','contact'))
    return once(r'<section id="selected".*?</main>',source,body+'</main>')


def layout(source, rel, lang, pre):
    pl = lang == 'pl'
    name = 'Dawid Karol Kołodziej' if pl else 'Dawid Karol Kolodziej'
    path = rel.parent.as_posix()
    home = path in ('.','pl')
    base = pre+('pl/' if pl else '')
    pages = [('profil','Profil'),('publikacje','Publikacje'),('organizacje','Organizacje'),('media','Media'),('galeria','Galeria')] if pl else [
             ('profile','Profile'),('publications','Publications'),('leadership','Leadership'),('media','Media'),('gallery','Gallery')]
    nav = ''
    for key,label in pages:
        current = ' aria-current="page"' if rel.parent.name==key else ''
        nav += f'<a href="{base}{key}/"{current}>{label}</a>'
    locale = re.search(r'<a class="locale-link"[^>]+href="([^"]+)"',source)[1]
    switch, alt = ('EN','English') if pl else ('PL','Polski')
    contact = 'Kontakt' if pl else 'Contact'
    target = '#contact' if home else 'mailto:'+SITE['email']
    main = 'Nawigacja główna' if pl else 'Main navigation'
    header = f'''<header class="site-nav"><div class="nav-inner container"><a class="brand" href="{base}index.html" aria-label="DKK. — {name}"><span class="brand-mark">DKK.</span></a>
    <nav class="nav-links" aria-label="{main}">{nav}</nav><div class="nav-right">
    <a class="locale-link" href="{locale}" lang="{switch.lower()}" aria-label="{switch} — {alt}">{switch}</a>
    <a class="direct contact-link" href="{target}">{contact} ↗</a>
    <button class="nav-toggle" type="button" data-menu-toggle aria-expanded="false" aria-controls="mobile-nav" aria-label="Menu"><span></span><span></span></button></div></div></header>
    <div class="mobile-panel" id="mobile-nav" aria-hidden="true" inert><div class="container"><nav aria-label="{main}">{nav}<a href="{target}">{contact} ↗</a></nav><p class="folio">Mackay · Australia</p></div></div>'''
    source = once(r'<header class="site-nav".*?(?=<main )',source,header)
    footer = f'''<footer class="footer"><div class="container"><div class="end-grid">
    <a class="footer-brand" href="{base}index.html">DKK.</a>
    <nav class="footer-nav" aria-label="{'Stopka' if pl else 'Footer'}">{nav}</nav>
    <div class="end-links"><a href="mailto:{SITE['email']}">{SITE['email']}</a>
    <a href="{SITE['linkedin']}">LinkedIn ↗</a><a href="{SITE['orcid']}">ORCID ↗</a><a href="{escape(SITE['scholar'])}">Google Scholar ↗</a></div></div>
    <div class="footer-bottom"><span>© {name}</span><a href="#top">{'Do góry' if pl else 'Back to top'} ↑</a></div></div></footer>'''
    source = once(r'<footer class="footer".*?</footer>',source,footer)
    if home:
        source = front(source,pl,pre,name)
    elif path in ('profile','pl/profil'):
        source = source.replace('Interdyscyplinarna droga zawodowa','Droga zawodowa').replace('An interdisciplinary professional journey','Career and practice')
        source=source.replace('href="#credentials"', 'href="#background"',1)
        source = once('<h1>.*?</h1>',source,'<h1>Dawid Karol<br><em>'+name.split()[-1]+'</em></h1>')
        source = once(r'<p class="p-hero__intro">.*?</p>',source,'<p class="p-hero__intro">Senior Mental Health Clinician · headspace Mackay</p>')
    elif path in ('media','pl/media','leadership','pl/organizacje','gallery','pl/galeria'):
        if 'media' in path:
            heading,photo = ('Rozmowy <em>w mediach</em>' if pl else 'In the <em>media</em>'),'18.webp'
        elif 'gal' in path:
            heading,photo = ('Archiwum <em>fotografii</em>' if pl else 'Photo <em>archive</em>'),None
        else:
            heading,photo = ('Organizacje <em>i funkcje</em>' if pl else 'Organisations <em>and roles</em>'),'spotkanie_profesjonalna_korekta.webp'
            source = source.replace('spotkanie_profesjonalna_korekta.webp','4.webp').replace('alt="Spotkanie organizacyjne"', 'alt="Szkolenie zawodowe"').replace('alt="Organisational meeting"', 'alt="Professional training"')
        source = once(r'<h1>.*?</h1>',source,'<h1>'+heading+'</h1>')
        if photo:
            item=next(f for f in PHOTOS if f['image'].endswith('/'+photo))
            source = source.replace('<section class="showcase-hero"><div class="container">',f'''<section class="showcase-hero"><div class="container"><figure class="opening-shot"><img src="{pre}{item['image']}" alt="{escape(item['title'][lang])}" fetchpriority="high"></figure>''')
    elif path in ('publications','pl/publikacje'):
        source = once('<h1 id="pub-title">.*?</h1>',source,'<h1 id="pub-title">'+('Publikacje <em>i badania</em>' if pl else 'Research <em>and writing</em>')+'</h1>')
        source = re.sub(r'<span class="pub-index">.*?</span>', '', source)
        source = re.sub(r'<span class="pub-hero__number">.*?</span>', '', source)
    else:
        work = next(w for w in WORKS if w['slug']==rel.parent.name)
        if work['status']=='preview':
            note='Podgląd redakcyjny. Publikacja nie jest jeszcze dostępna.' if pl else 'Editorial preview. This work is not yet available.'
            label='Wróć do publikacji' if pl else 'Browse publications'
            route=base+pages[1][0]+'/'
            source=once('<main .*?</main>',source,f'''<main id="main" class="preview-page container">
            <div class="detail-cover"><img src="{pre}{work['cover']}" alt="{escape(work['title'][lang])}"></div>
            <h1>{escape(work['title'][lang])}</h1><p>{note}</p>
            <a href="{route}" class="pen">{label} ↗</a></main>''')
            source=re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*',lambda m:m[1]+note,source)
        if work['status']=='published':
            meta = {'citation_title':work['title'][lang],'citation_author':'Kołodziej, Dawid Karol' if pl else 'Kolodziej, Dawid Karol','citation_publication_date':work['date'].replace('-','/')}
            if work.get('doi') and work.get('doiStatus','active') in ('active','author-provided'):
                meta['citation_doi']=work['doi']
            source=source.replace('</head>',''.join(f'<meta name="{k}" content="{escape(v)}">' for k,v in meta.items())+'</head>')
    if pl:
        source=source.replace('Zbiór artykułów, opracowań badawczych, opracowań roboczych, książek i tekstów edukacyjnych. Otwórz publikację, aby poznać jej kontekst, źródło i dostępne wydania.', 'Artykuły, książki i opracowania z zakresu psychologii, edukacji i praktyki klinicznej. Przy każdej publikacji znajdziesz jej opis i dostępne wydania.')
        source=source.replace('Australijski psychoterapeuta (również online) · Specjalista zdrowia psychicznego · Doradca · Lider organizacji','Psychoterapeuta i doradca pracujący w Australii. Prowadzę też konsultacje online.')
        source=source.replace('Kierowanie organizacjami, rozwojem kompetencji i inicjatywami edukacyjnymi obok pracy w obszarze zdrowia psychicznego.', 'Oprócz pracy klinicznej kieruję organizacjami i rozwijam programy kształcenia specjalistów.')
        source=source.replace('Jak rozwijała się<br><em>moja praca.</em>', 'Moja droga<br><em>zawodowa</em>')
    else:
        source=source.replace('Australia-based Mental Health Clinician · Psychotherapist (online) · Counsellor · Organisational Leader','Psychotherapist and counsellor based in Australia. I also offer online consultations.')
    if path in ('leadership','pl/organizacje','media','pl/media'):
        media = 'media' in path
        link = ('Zobacz materiały' if pl else 'Browse coverage') if media else ('Poznaj organizacje' if pl else 'Explore organisations')
        source = source.replace('Przeglądaj kolekcję ↘' if pl else 'Explore the collection ↘',link+' ↓')
        if not media:
            source=source.replace('<span class="showcase-hero__count">01 / 03</span>', '')
    if not home and 'class="skip"' not in source:
        skip='Przejdź do treści' if pl else 'Skip to content'
        source=source.replace('<header class="site-nav">',f'<a class="skip" href="#main">{skip}</a><header class="site-nav">')
    source=re.sub(r'<link rel="stylesheet" href="[^"]*css/editorial.css[^"]*">','',source)
    source=source.replace('</head>',f'<link rel="stylesheet" href="{pre}css/editorial.css"></head>')
    return source
