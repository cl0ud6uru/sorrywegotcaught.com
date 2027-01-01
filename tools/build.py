"""Static edition. Only explicit public files ever enter the release tree."""
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from html import escape as esc
import hashlib, json, re, sys
from dates import archive_order, newest, elapsed
ROOT = Path(__file__).resolve().parents[1]
SRC, ASSETS = ROOT/'site-src', ROOT/'assets'
HOST = 'https://sorrywegotcaught.com'
if len(sys.argv)!=2 or not re.fullmatch(r'release-[a-z0-9-]+',sys.argv[1]):raise SystemExit('Expected a new release-NAME')
OUT = ROOT/sys.argv[1]
OUT.mkdir(exist_ok=False)
obj = json.loads((SRC/'cases.json').read_text())
cases, families = archive_order(obj['cases']), obj['bingo']
count = len(cases)
# Display numbers follow the full edition. Only permanent IDs go in links and anchors.
for position, case in enumerate(cases, 1):
    case['display'] = f'{position:02d}'
excerpts = json.loads((SRC/'receipts.json').read_text())
blocked = {'mercurynews.com','nytimes.com','fortune.com','cnn.com','x.com','twitter.com','thehindu.com','wired.com','bbc.com','web.archive.org'}
if sum(len(c['sources']) for c in cases) != len(excerpts) or set(excerpts)!={str(s['id']) for c in cases for s in c['sources']}:
    raise ValueError('Every reference must have exactly one local clipping')
for rec in excerpts.values():
    if not rec['topic'].strip() or not rec['excerpt'].strip() or len(rec['excerpt'].split())>25:
        raise ValueError('Each clipping needs a subject and a short reviewed excerpt')
last = newest(cases)
if not count or len({c['number'] for c in cases}) != count:
    raise ValueError('Expected unique case numbers')
for c in cases:
    if type(c['number']) is not int or not 0 < c['number'] < 100000 or not c['tags'] or not set(c['tags']) <= set(families):
        raise ValueError('Invalid case number or Bingo tag')
    if not c['sources'] or not all(c[k].strip() for k in ('company','person','incident','response','stamp','note')):
        raise ValueError('Incomplete case')
    for ref in c['sources']:
        if set(ref) != {'id','label'} or not ref['label'].strip():
            raise ValueError('Source references include only the clipping ID and credit')
    if 'apologyDate' in c:
        c['date']=date.fromisoformat(c['apologyDate']).strftime('%d %b %Y').lstrip('0')

def emit(name,data):
    path=OUT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data if isinstance(data,bytes) else data.encode('utf-8'))

def asset(name,data):
    content=data if isinstance(data,bytes) else data.encode()
    fn=f'{name.split(".")[0]}-{hashlib.sha256(content).hexdigest()[:10]}.{name.split(".")[-1]}'
    emit(fn,content)
    return '/'+fn

for name in ['anton-LICENSE.txt','archivo-LICENSE.txt','anime-LICENSE.txt']:
    emit(name,(ASSETS/name).read_bytes())
css_text=(SRC/'paper.css').read_text()
for family in ['anton','archivo']:
    b=(ASSETS/(family+'.woff2')).read_bytes()
    path=asset(family+'.woff2',b)
    css_text=css_text.replace('/'+family+'.woff2',path)
css=asset('paper.css',css_text)
icon=asset('mark.svg',(SRC/'mark.svg').read_bytes())
clock=(SRC/'counter.js').read_text()
filterjs=(SRC/'archive.js').read_text()
js=asset('archive.js',clock+'\n'+filterjs)
anime=asset('anime.js',(ASSETS/'anime-5.1.0.min.js').read_bytes())

def path(c):return f'/case/{c["number"]:02d}/'
def anchor(c):return {1:'meta',2:'anthropic'}.get(c['number'],f'file-{c["number"]:02d}')
def phrase(key):return f'/?bingo={key}#archive'
def header(title,desc,url,front=False):
    script=f'<script defer src="{js}"></script><script defer src="{anime}"></script>' if front else ''
    right=(f'<a class="clock" href="#colophon" title="Last archived apology: {last.isoformat()} · Eastern time">Days since last tech apology: <strong data-last="{last.isoformat()}">{elapsed(last)}</strong></a>' if front else '<a class="back" href="/#archive">← All files</a>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="theme-color" content="#f5f1e5">
<link rel="canonical" href="{HOST}{url}"><meta property="og:type" content="{'website' if front else 'article'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{HOST}{url}">
<link rel="icon" href="{icon}"><link rel="stylesheet" href="{css}">{script}</head>
<body class="{'front' if front else 'inside'}" id="top"><a class="skip" href="#{'archive' if front else 'file'}">Skip to the {'archive' if front else 'file'}</a>
<header class="folio"><a href="/" class="logo"><span aria-hidden="true">◉</span> Silicon Tears</a>{right}</header>'''

def footer():
    return f'''<footer><div class="endline"><span>Independent archive &nbsp; / &nbsp; {count} files online</span><a href="#top">Back to top ↑</a></div>
<details id="colophon"><summary>How we file the receipts</summary><div class="fineprint">
<p>We put the incident next to the response. Quotation marks mean a direct excerpt, with punctuation and capitalization adjusted for display. Everything else is a summary. Stamps are our labels, not verbatim quotes or judgments about intent.</p>
<p>Apology Bingo groups recurring phrases and close variations. A backtrack is a change of course without a clear apology. We mark those separately and don’t reset the counter for them.</p>
<p>The counter measures calendar days in New York since the latest dated apology in this archive, not every apology on the internet. Last logged: <time datetime="{last.isoformat()}">{last.strftime('%B %d, %Y')}</time>. Some older files only have a month. Every receipt includes a short excerpt here. We credit the source even when it requires a subscription or login. We only link out when we could read the relevant passage signed out. Access elsewhere can change.</p>
</div></details></footer></body></html>'''

# Only individually reviewed posts may bypass the X domain block.
reviewed_posts = {
    (67, '67-1'): 'https://x.com/pdiscoveryio/status/2138892406829502831',
    (67, '67-2'): 'https://x.com/pdiscoveryio/status/2138898417078419763',
    (67, '67-6'): 'https://x.com/pdiscoveryio/status/2139125357022466345',
    (66, '66-6'): 'https://x.com/dhh/status/2139015616312861131',
    (66, '66-7'): 'https://x.com/dhh/status/2139017003025432986',
    (64, '64-1'): 'https://x.com/AnthropicAI/status/2138823724597948788',
    (65, '65-3'): 'https://x.com/GennaBain/status/2138012553863446999',
    (65, '65-4'): 'https://x.com/TwitchSupport/status/2138333354718314942',
    (63, '63-4'): 'https://x.com/Zoho/status/2138343369256706460',
    (62, '62-1'): 'https://x.com/thsottiaux/status/2138705110570336332',
    (62, '62-2'): 'https://x.com/thsottiaux/status/2138488687654748540',
    (62, '62-5'): 'https://x.com/thsottiaux/status/2138708920264990785',
}

def receipts(c):
    items=[]
    for s in c['sources']:
        rec=excerpts[str(s['id'])]
        more=''
        if 'open_url' in rec:
            # Outside links are opt-in; a credit and a clipping are always visible.
            u=rec['open_url']; parts=urlsplit(u)
            if (parts.scheme!='https' or not parts.hostname or parts.username is not None or
                parts.password is not None or parts.port not in (None,443) or any(ord(ch)<33 or ch.isspace() or ch==chr(92) for ch in u) or
                (any(parts.hostname==d or parts.hostname.endswith('.'+d) for d in blocked) and
                 reviewed_posts.get((c['number'], s['id'])) != u) or 'share=' in u):
                raise ValueError(f'Unapproved receipt link: {s["id"]}')
            reviewed=date.fromisoformat(rec['checked'])
            review_note = 'Source checked' if u in reviewed_posts.values() or parts.hostname == 'www.reuters.com' else 'Read signed out'
            label='Open PDF' if parts.path.lower().endswith('.pdf') else 'Read original'
            more=(f'<a class="original" href="{esc(u)}" target="_blank" rel="noopener noreferrer" '
                  f'title="{review_note} on {reviewed:%d %b %Y}" aria-label="{label}: {esc(s["label"])}, new tab">{label} ↗</a>')
        items.append(f'''<li><div class="credit"><cite>{esc(s['label'])}</cite>{more}</div>
<span class="subject">{esc(rec['topic'])}</span><blockquote>“{esc(rec['excerpt'])}”</blockquote></li>''')
    return ('<section id="receipts" aria-labelledby="receipt-title" tabindex="-1"><h2 id="receipt-title">Receipts</h2>'
            '<ol class="sources">'+''.join(items)+'</ol></section>')

def clip(c,detail=False):
    num=c['display']; name=esc(c['company']); who=''
    if c['person']!=c['company']:who=' <span class="who">· '+esc(c['person'])+'</span>'
    extra=(' <span class="qual">Backtrack</span>' if 'backtrack' in c['tags'] else ' <span class="qual">Limited</span>' if c.get('limited') else '')
    label='The apology'
    if 'backtrack' in c['tags']:label='The apology <span class="absent">/ No explicit apology</span>'
    context = f'<span class="subject">{esc(c["context"])}</span>' if c.get('context') else ''
    main=esc(c['incident']); hd='h1' if detail else 'h2'
    if not detail:main=f'<a href="{path(c)}">{main}</a>'
    primary=c['tags'][0];turn='The deflection' if primary!='own-it' else 'The deflection <span class="absent">None offered</span>'
    stamp=f'<a class="stamp" href="{phrase(primary)}" data-phrase="{primary}" title="Apology Bingo: {esc(families[primary])}">{esc(c["stamp"].upper())}</a>'
    attrs='' if detail else f' data-num="{num}" data-case-id="{c["number"]:02d}" data-tags="{esc(" ".join(c["tags"]))}" data-note="{esc(c["note"])}"'
    ident='file' if detail else anchor(c)
    top=f'<div class="meta"><span>{num} / {name}</span> <span class="date">· &nbsp;{esc(c["date"])}</span>{extra}</div>'
    actions=''
    if not detail:
        actions=f'<div class="actions"><a class="open-file" aria-label="Open file {num}, {name}" href="{path(c)}">Open file →</a><a class="receipt" href="{path(c)}#receipts" aria-label="Read receipts for {name} file {num}">Receipts <span aria-hidden="true">↓</span></a></div>'
    return f'''<article class="clip" id="{ident}"{attrs}>{top}
<dl><dt>Caught{who}</dt><dd><{hd} class="incident">{main}</{hd}>{context}</dd>
<dt>{label}</dt><dd class="response">{esc(c['response'])}</dd>
<dt>{turn}</dt><dd class="imprint">{stamp}</dd></dl>{actions}</article>'''

board=''.join(f'<a class="square" href="{phrase(key)}" data-phrase="{key}"><span>{esc(title)}</span> <small>{sum(key in c["tags"] for c in cases):02d}</small></a>' for key,title in families.items())
controls=f'''<section class="tools" id="archive" aria-label="Search and browse the archive">
<div class="bar"><span class="tally" role="status" aria-live="polite" aria-atomic="true">{count} files</span>
<label class="search" hidden><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 7 7"/></svg><input type="search" maxlength="100" id="q" placeholder="Search the archive" autocomplete="off" aria-label="Search the archive"></label>
<button type="button" id="bingo" aria-expanded="false" aria-controls="board" hidden><svg width="16" height="16" viewBox="0 0 18 18" aria-hidden="true" fill="currentColor"><path d="M0 0h5v5H0zM7 0h5v5H7zM14 0h4v5h-4zM0 7h5v5H0zM14 7h4v5h-4zM0 14h5v4H0zM7 14h5v4H7zM14 14h4v4h-4z"/><circle cx="9.5" cy="9.5" r="2.5"/></svg>Apology Bingo <span class="plus" aria-hidden="true">+</span></button></div>
<div class="board" id="board" hidden><p>Pick a phrase to see who used it. Close variations count.</p><div class="squares">{board}</div></div>
<div class="active" hidden><span class="current"></span><button id="reset" type="button">Clear filters ×</button></div>
</section>'''
front=header('Sorry We Got Caught. — Silicon Tears','Tech’s apologies have a short shelf life. We keep the receipts. Search the case files or play Apology Bingo.','/',True)
front+='''<main><h1 class="banner">SORRY WE<br><em>GOT CAUGHT.</em></h1>
<p class="deck">Tech’s apologies have a short shelf life. <b>We keep the receipts.</b></p>'''+controls
front+='<section class="clips" aria-label="Case files">'+'\n'.join(clip(c) for c in cases)+'</section><p id="empty" hidden>No matching files. Try a company, a year or a shorter phrase.</p></main>'+footer()
emit('index.html',front)
for i,c in enumerate(cases):
    num=c['display']
    page=header(f'{num} / {c["company"]} — Sorry We Got Caught.',c['incident']+' '+c['response'],path(c))
    page+=f'<main><a href="/" class="mini">SORRY WE <em>GOT CAUGHT.</em></a>{clip(c,True)}'
    page+=f'<section class="evidence"><h2>The fine print</h2><p>{esc(c["note"])}</p>'
    if 'receipt' in c:page+=f'<blockquote>{esc(c["receipt"])}</blockquote>'
    if c.get('timeline'):
        page+='<section id="timeline" aria-labelledby="timeline-title"><h2 id="timeline-title">Apology timeline</h2><dl>'
        for event in c['timeline']:
            day = date.fromisoformat(event['date'])
            label = f'{day:%b} {day.day}, {day.year}'
            page+=(f'<dt><time datetime="{day.isoformat()}">{label}</time> · {esc(event["label"])}</dt>'
                   f'<dd><p>{esc(event["text"])}</p></dd>')
        page+='</dl></section>'
    page+=receipts(c)
    page+='<h2>Apology Bingo</h2><nav class="related" aria-label="Related files by phrase">'+''.join(f'<a href="{phrase(k)}">{esc(families[k])}</a>' for k in c['tags'])+'</nav></section>'
    page+='<nav class="pages" aria-label="Case navigation">'
    if i>0:page+=f'<a href="{path(cases[i-1])}">← {cases[i-1]["display"]}</a>'
    page+=f'<a href="/#{anchor(c)}">Back to archive</a>'
    if i+1<count:page+=f'<a href="{path(cases[i+1])}">{cases[i+1]["display"]} →</a>'
    page+='</nav></main>'+footer();emit(path(c).strip('/')+'/index.html',page)
emit('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{HOST}{u}</loc></url>\n' for u in ['/']+[path(c) for c in cases])+'</urlset>\n')
emit('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {HOST}/sitemap.xml\n')
print(count,'files;',sum(len(c['sources']) for c in cases),'sources;',len(families),'bingo filters; latest',last, 'ET;',elapsed(last),'days;',OUT.name)
