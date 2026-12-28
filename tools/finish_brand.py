#!/usr/bin/env python3
"""Final public-facing editorial polish for both site languages.

Run after the EN name localiser, before sitemap generation. Operates on the
generated HTML, so updates in build.py / showcase_pages.py remain compatible.
Do not replace genuine publication source URLs or alter work metadata.
"""
from pathlib import Path
from html import escape
import re
import hashlib
from editorial import layout
import json

ROOT=Path(__file__).resolve().parents[1]

def translate_publications(page,lang):
    pl=lang=='pl'
    variants={
       'DKK / SELECTED COVERS':'',
       'DKK / SELECTED COVER':'',
       'DKK. / PUBLICATION ARCHIVE':'DKK. / PUBLIKACJE' if pl else 'DKK. / PUBLICATIONS',
       'THE COMPLETE ARCHIVE / INDEX 001':'PEŁNA LISTA PUBLIKACJI' if pl else 'ALL PUBLICATIONS',
       'A LIVING ARCHIVE / 2026':'PUBLIKACJE / 2026' if pl else 'PUBLICATIONS / 2026',
       'DIGITAL EDITIONS / GOOGLE PLAY':'WYBRANE WYDANIA CYFROWE' if pl else 'DIGITAL EDITIONS',
       'WYBRANE WYDANIA CYFROWE / GOOGLE PLAY':'WYBRANE WYDANIA CYFROWE',
       'Find me on<br><em>Google Play Books.</em>':'Digital<br><em>editions.</em>',
       'Dostępne w<br><em>Google Play Books.</em>':'Wydania<br><em>cyfrowe.</em>',
       "A selection of available digital editions. The growing catalogue above includes links to the relevant stores and source records.":"Books and other works are distributed through Apple Books, Google Play Books and Amazon as editions become available. Verified free-access records are linked on each publication page; additional ICI blog links will be added when confirmed.",
       "Wybrane dostępne wydania cyfrowe. Rozwijający się katalog powyżej zawiera odnośniki do księgarni i źródeł.":"Publikacje są stopniowo udostępniane w Apple Books, Google Play Books i Amazon. Zweryfikowane materiały w otwartym dostępie znajdziesz na stronach poszczególnych prac; odnośniki do bloga ICI zostaną uzupełnione po ich potwierdzeniu.",
       'AN INDEPENDENT COLLECTION · EST. 2025':'WRITING · RESEARCH · BOOKS',
       'NIEZALEŻNA KOLEKCJA · OD 2025':'ARTYKUŁY · BADANIA · KSIĄŻKI',
       'DKK. / INDEPENDENT ARCHIVE':'DKK. / PUBLICATIONS',
       'DKK. / NIEZALEŻNE ARCHIWUM':'DKK. / PUBLIKACJE',
       'An independent collection. New work is added as it is published.':'A growing collection of authored works, updated as new editions are released.',
       'Niezależna kolekcja. Nowe prace są dodawane wraz z ich publikacją.':'Rozwijający się dorobek autorski, uzupełniany wraz z publikacją kolejnych prac.',
       'DKK / INDEPENDENT ARCHIVE':'DKK / PUBLICATIONS',
    }
    for old,new in variants.items():
        page=page.replace(old,new)
    # Single set of author-library destinations, without repeating retailers under each work.
    if 'class="gp-section" id="bookstores"' in page:
        site = json.loads((ROOT/'data/site.json').read_text('utf-8'))
        intro = ('Pełną listę prac i cytowań znajdziesz w moich profilach naukowych.' if pl else
                 'Explore my research profiles for publications and citations.')
        title = 'Profile naukowe' if pl else 'Research profiles'
        destinations = (('Google Scholar', site['scholar']), ('ORCID', site['orcid']))
        from html import escape as esc
        links = ''.join(
            '<a href="'+esc(url, quote=True)+'" target="_blank" rel="noopener noreferrer">'+
            esc(label)+' ↗</a>' for label,url in destinations
        )
        works = json.loads((ROOT/'data/publications.json').read_text('utf-8'))
        prefix = '../../' if pl else '../'
        shelves = ''
        for pending in (True, False):
            cards = []
            for item in works:
                if pending:
                    if item['status'] != 'in_progress':
                        continue
                    url = prefix + ('pl/publikacje/' if pl else 'works/') + item['slug'] + '/'
                else:
                    if item['status'] != 'published' or not any(x['label']=='Zenodo' for x in item['links']):
                        continue
                    code = item.get('googlePlayId', '')
                    if not re.fullmatch('[A-Za-z0-9_-]+', code):
                        continue
                    url = 'https://play.google.com/store/books/details?id=' + code
                name = item.get('titleShort', item['title'])[lang]
                cards.append('<a href="'+esc(url)+'"><img loading="lazy" alt="" src="'+prefix+esc(item['cover'])+'"><span>'+esc(name)+' ↗</span></a>')
            if cards:
                heading = ('W przygotowaniu' if pl else 'Work in progress') if pending else 'Google Play Books'
                anchor = 'in-progress' if pending else 'google-books'
                series_links = ''
                if not pending:
                    # The Google-hosted series may contain only some of the complete on-site shelf.
                    series = {}
                    for item in works:
                        if item.get('status') != 'published' or not any(x['label'] == 'Zenodo' for x in item['links']):
                            continue
                        info = item.get('googlePlaySeries', {})
                        series_id, series_title = info.get('id', ''), info.get('title', '')
                        if re.fullmatch(r'[A-Za-z0-9_-]+', series_id) and series_title:
                            series[series_id] = series_title
                    series_links = ''.join(
                        '<p><a href="https://play.google.com/store/books/series?id='+esc(series_id, quote=True)+
                        '" target="_blank" rel="noopener noreferrer">'+
                        esc(('Zobacz serię w Google Play: ' if pl else 'View series on Google Play: ')+series_title)+' ↗</a></p>'
                        for series_id, series_title in series.items()
                    )
                shelves += '<div class="author-shelf" id="'+anchor+'"><h2>'+heading+'</h2>'+series_links+'<div>'+''.join(cards)+'</div></div>'
        replacement = ('<section class="gp-section" id="bookstores"><div class="container">'+
             shelves+'<div class="gp-section__top">'+
             '<h2>'+esc(title)+'</h2><p>'+esc(intro)+'</p></div>'+
             '<nav class="detail-actions" aria-label="'+esc(title)+'">'+links+'</nav>'+
             '</div></section>')
        page,count = re.subn(r'<section class="gp-section" id="bookstores">.*?</section>',
                    lambda _:replacement,page,count=1,flags=re.S)
        if count!=1:
            raise RuntimeError('Digital-editions shelf replacement failed')
    # Editorial cover-stack caption is redundant; remove instead of leaving empty decoration.
    page=re.sub(r'<span class="pub-stack__caption">\s*</span>','',page)
    return page

def revise_timeline(page,lang):
    note=re.search(r'<p class="dkk-timeline-note">([\s\S]*?)</p>',page)
    if not note:
        return page
    label=('2009 — pierwsze praktyki społeczne. Od 2013 — praktyka zawodowa w poradnictwie.'
           if lang=='pl' else
           '2009 — first charity placements. Professional counselling practice since 2013.')
    page=page[:note.start()]+page[note.end():]
    # Place the explanatory note in normal flow, above the actual chronology.
    page,count=re.subn(r'(<div class="journey-grid">[\s\S]*?</h2>\s*</div>)(<div class="timeline">)',
        lambda m: m.group(1)+m.group(2)+'<p class="dkk-timeline-context">'+escape(label)+'</p>',
        page,count=1)
    if count!=1: raise RuntimeError('Timeline insertion failed')
    return page

def main():
    pages=sorted(ROOT.glob('**/index.html'))
    for path in pages:
        # Skip non-public build helper folders if any are ever added.
        rel=path.relative_to(ROOT)
        lang='pl' if rel.parts[0]=='pl' else 'en'
        pl=lang=='pl'
        source=path.read_text('utf-8')
        source=source.replace('PERSONAL / ARCHIVE','PROFIL / DZIAŁALNOŚĆ' if pl else 'PROFESSIONAL / PROFILE')
        source=source.replace('PERSONAL ARCHIVE','PROFIL ZAWODOWY' if pl else 'PROFESSIONAL PROFILE')
        source=source.replace('INDEPENDENT DIGITAL ARCHIVE','PROFIL ZAWODOWY' if pl else 'PROFESSIONAL WEBSITE')
        source=source.replace('NIEZALEŻNE ARCHIWUM CYFROWE','PROFIL ZAWODOWY')
        source=source.replace('AN INDEPENDENT ARCHIVE','PROFESSIONAL WEBSITE')
        source=source.replace('DKK / PERSONAL ARCHIVE','DKK / PROFIL' if pl else 'DKK / PROFILE')
        source=source.replace('DKK / INDEPENDENT ARCHIVE','DKK / PROFIL' if pl else 'DKK / PROFILE')
        source=source.replace('DKK. / INDEPENDENT DIGITAL ARCHIVE','DKK. / PUBLICATIONS')
        source=source.replace('sdkk@psychopedagog.org','dkk@hqici.com')
        source=translate_publications(source,lang)
        if rel.as_posix() == 'pl/publikacje/index.html':
            source=source.replace('id="publication-dialog-title">Publication</h2>',
                                  'id="publication-dialog-title">Publikacja</h2>')
            source=source.replace('DKK. / PUBLICATIONS', 'DKK. / PUBLIKACJE')
        if rel.as_posix() in ('publications/index.html','pl/publikacje/index.html'):
            # Version the publication stylesheet to invalidate cached pre-spotlight CSS.
            css_file=ROOT/'css/publications.css'
            css_source=css_file.read_text('utf-8')
            css_version=hashlib.sha256(css_file.read_bytes()).hexdigest()[:12]
            source,ncss=re.subn(r'(href="[^"]*css/publications\.css)(?:\?[^"]*)?(")',
                lambda m:m.group(1)+'?v='+css_version+m.group(2),source,count=1)
            if ncss!=1:raise RuntimeError('Publication stylesheet not linked')
            # Critical component CSS is embedded, so a stale CDN asset can never
            # cause a cover to expand to its full natural dimensions again.
            start_marker='/* BEGIN DKK SPOTLIGHT COMPONENT */'
            end_marker='/* END DKK SPOTLIGHT COMPONENT */'
            # Remove stale critical rules even if there are no spotlight works.
            source,previous_critical=re.subn(
                r'<style id="dkk-spotlight-critical">[\s\S]*?</style>',
                '',source,flags=re.S
            )
            if previous_critical>1:
                raise RuntimeError('Duplicate critical spotlight style blocks')
            if 'id="featured-publications"' in source:
                if start_marker not in css_source or end_marker not in css_source:
                    raise RuntimeError('Spotlight CSS markers missing')
                critical=css_source.split(start_marker,1)[1].split(end_marker,1)[0].strip()
                source=source.replace('</head>','<style id="dkk-spotlight-critical">'+critical+'</style></head>',1)
            # Force refresh of the modal script after each JS change.
            version=hashlib.sha256((ROOT/'js/publications.js').read_bytes()).hexdigest()[:12]
            source=re.sub(r'(src="[^"]*js/publications\.js)(?:\?[^"]*)?(")',
                          lambda m:m.group(1)+'?v='+version+m.group(2), source)
        if rel.as_posix() in ('index.html','pl/index.html'):
            source=source.replace('QUEENSLAND · AUSTRALIA','POLSKA · AUSTRALIA' if pl else 'AUSTRALIA')
            source=source.replace('DKK / PROFESSIONAL WEBSITE','DKK / PROFIL' if pl else 'DKK / PROFILE')
            source=re.sub(r'<span class="eyebrow">(?:2009 EARLY CHARITY PLACEMENTS / PROFESSIONAL WORK FROM 2013|2009 PIERWSZE PRAKTYKI SPOŁECZNE / PRACA ZAWODOWA OD 2013)</span>',
                '<span class="eyebrow">'+('POLSKA · AUSTRALIA · KONSULTACJE ONLINE' if pl else 'AUSTRALIA · ONLINE CONSULTATIONS')+'</span>',source)
            source=revise_timeline(source,lang)
        if rel.as_posix() in ('profile/index.html','pl/profil/index.html'):
            source=source.replace('DKK / QUEENSLAND · AUSTRALIA','POLSKA · AUSTRALIA' if pl else 'AUSTRALIA')
        # Rely on assets committed in repository; do not link unknown external images.
        depth=len(rel.parts)-1
        pre='../'*depth
        if 'css/brand-fixes.css' not in source:
            source=source.replace('</head>','<link rel="stylesheet" href="'+pre+'css/brand-fixes.css"></head>',1)
        if 'apple-touch-icon' not in source:
            source=source.replace('</head>','<link rel="apple-touch-icon" sizes="180x180" href="'+pre+'assets/apple-touch-icon.png"><link rel="icon" type="image/png" sizes="32x32" href="'+pre+'assets/favicon-32x32.png"></head>',1)
        source=re.sub(r'<meta name="theme-color"[^>]*>', '', source)
        source=re.sub(r'<meta name="color-scheme"[^>]*>',
                      '<meta name="color-scheme" content="dark"><meta name="theme-color" content="#09080e">', source)
        source=re.sub(r'<link rel="preconnect" href="https://fonts[.][^>]*>', '', source)
        source=layout(source,rel,lang,pre)
        # Version each shared stylesheet so a new palette is never mixed with cached styles.
        def version_style(match):
            asset=ROOT/match.group(2)
            version=hashlib.sha256(asset.read_bytes()).hexdigest()[:12]
            return match.group(1)+'?v='+version+'"'
        source=re.sub(r'(href="(?:[.][.]/)*(css/[a-z-]+[.]css))(?:[?][^"]*)?"', version_style, source)
        source=re.sub(r'(src="(?:[.][.]/)*(js/(?:main|showcase)[.]js))(?:[?][^"]*)?"', version_style, source)
        path.write_text(source,'utf-8')
    print('Finished',len(pages),'pages with corrected branding, biography and layout labels')

if __name__=='__main__':main()
