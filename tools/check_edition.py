"""Verify the numbered public edition against the public source data."""
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import json,sys,re
from dates import archive_order, newest
if not __debug__:raise SystemExit('Run checks without Python optimization')
root=Path(__file__).resolve().parents[1]
site=root/sys.argv[1]
raw=(root/'site-src/cases.json').read_text(); obj=json.loads(raw); rows=archive_order(obj['cases'])
receipts=json.loads((root/'site-src/receipts.json').read_text())
assert 'share=' not in raw
html=(site/'index.html').read_text()
page=BeautifulSoup(html,'html.parser')
assert len(page.select('article'))==len(rows) and page.select_one('[data-last]')['data-last']==newest(rows).isoformat()
assert 'What they did' not in html and 'What they said' not in html
assert page.select_one('#anthropic .stamp').text=='LED TO CONFUSION'
assert page.select_one('#anthropic dt').get_text().upper()=='CAUGHT · ADDY OSMANI & ANTHROPIC'
assert page.select_one('#meta .incident').text=='“Humans are so stupid.”'
assert [c['number'] for c in rows if 'missed-the-mark' in c['tags']]==[5,20,21]
assert str(len(rows))+' files online' in page.footer.text
cards = page.select('article')
assert [a.select_one('.meta span').text.split(' / ')[0] for a in cards] == [
    f'{n:02d}' for n in range(1,len(rows)+1)
], 'Archive numbers must run from 01 in date order'
ids = [int(card['data-case-id']) for card in cards]
assert [n for n in ids if n in {1, 2, 3, 4, 61}] == [1, 2, 3, 4, 61], 'December dates out of order'
assert archive_order(rows[::-1]) == rows, 'order must not depend on insertion'
for i, (row, card) in enumerate(zip(rows, cards)):
    num = f'{i+1:02d}'
    url = f"/case/{row['number']:02d}/"
    assert ids[i]==row['number'] and card['data-num']==num and card.select_one('.open-file')['href']==url
    assert card.select_one('.open-file')['aria-label'] == f"Open file {num}, {row['company']}"
    assert card.select_one('.receipt')['aria-label'] == f"Read receipts for {row['company']} file {num}"
    assert card.select_one('.incident a')['href']==url and card.select_one('.stamp')['data-phrase']==row['tags'][0]
    assert card['data-tags'].split()==row['tags'] and card.select_one('.receipt')['href']==url+'#receipts'
    p=BeautifulSoup((site/url.strip('/')/'index.html').read_text(),'html.parser')
    expected = [f'/case/{ids[j]:02}/' for j in (i-1, i+1) if 0 <= j < len(ids)]
    assert [a['href'] for a in p.select('.pages a[href^="/case/"]')] == expected, num
    labels = ([f'← {i:02d}'] if i else []) + ([f'{i+2:02d} →'] if i+1<len(rows) else [])
    assert [a.text for a in p.select('.pages a[href^="/case/"]')] == labels, num
    assert p.select_one('.pages a[href^="/#"]')['href']=='/#'+card['id']
    heading = f"{num} / {row['company']}"
    assert p.title.text.startswith(heading+' — ') and p.select_one('meta[property="og:title"]')['content']==p.title.text
    for a in [card,p.article]:
        assert a.select_one('.meta span').text == heading, num
        assert a.select_one('.date').text.lstrip('·').strip() == row['date'], num
        assert a.select_one('.response').text==row['response'] and a.select_one('.incident').text==row['incident'] and a.select_one('.stamp').text==row['stamp'].upper(),num
        assert len(a.select('dt'))==3 and a.select('dt')[0].text.startswith('Caught') and a.select('dt')[1].text.startswith('The apology')
    events = row.get('timeline', [])
    assert bool(p.select_one('#timeline')) == bool(events) and not card.select_one('#timeline'), num
    assert [t['datetime'] for t in p.select('#timeline time')] == sorted(e['date'] for e in events), num
    assert [d.text for d in p.select('#timeline dd')] == [e['text'] for e in events], num
    assert p.select_one('.evidence p').text==row['note'] and [a['href'] for a in p.select('.sources a')]==[receipts[s['id']]['open_url'] for s in row['sources'] if receipts[str(s['id'])].get('open_url')]
    assert p.select_one('link[rel=canonical]')['href']=='https://sorrywegotcaught.com'+url
for entry in site.rglob('*.html'):
    body=entry.read_text();assert not re.search('(?i)javascript:|<style|<iframe|<form|<script(?! defer src="/)|/home/|share=',body)
    for a in re.findall(r'(?:href|src)="(/[^" ]*)"',body):
        t=site/urlsplit(a).path.lstrip('/');assert (t/'index.html' if t.is_dir() else t).is_file(),(entry,a)
print('PASS:',len(rows),'file pairs; sources',sum(len(c['sources']) for c in rows),'; all internal paths, direct links, labels, canonical URLs and CSP-safe assets verified')
