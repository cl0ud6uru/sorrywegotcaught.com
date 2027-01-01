"""Prove that every receipt opens locally and retains a reviewed clipping and credit."""
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import json,sys
if not __debug__:raise SystemExit('Run checks without Python optimization')
root=Path(__file__).resolve().parents[1]
site=root/sys.argv[1]
front=BeautifulSoup((site/'index.html').read_bytes(),'html.parser',from_encoding='utf-8')
rows=json.loads((root/'site-src/cases.json').read_text())['cases']
assert not [a['href'] for a in front.select('a[href]') if urlsplit(a['href']).netloc], 'Homepage must not send readers to an outside publisher'
clips=json.loads((root/'site-src/receipts.json').read_text())
seen=set(); external=set(); local_only=0
for c in rows:
    n=f"{c['number']:02d}"
    action=front.select_one(f'[data-case-id="{n}"] .receipt')
    assert action['href']==f'/case/{n}/#receipts' and not action.has_attr('target'),n
    html=(site/'case'/n/'index.html').read_text()
    p=BeautifulSoup(html,'html.parser'); assert p.select_one('#receipts h2') and p.select_one('#receipts .sources'),n
    items=p.select('#receipts .sources li'); assert len(items)==len(c['sources']),n
    for item,s in zip(items,c['sources']):
        key=str(s['id']); seen.add(key); row=clips[key]; block=item.select_one('blockquote')
        assert block is not None and block.text=='“'+row['excerpt']+'”',key
        assert s['label'] in item.get_text() and row['topic'] in item.get_text(),key
        if row.get('open_url'):
            assert item.select_one('a')['href']==row['open_url'],key
            assert item.select_one('a')['target']=='_blank' and 'noreferrer' in item.select_one('a')['rel']
            external.add(row['open_url'])
        else:
            assert not item.select('a'),key
            local_only+=1
    outbound=[a['href'] for a in p.select('a[href]') if urlsplit(a['href']).netloc]
    assert outbound==[clips[s['id']]['open_url'] for s in c['sources'] if clips[str(s['id'])].get('open_url')],n
    expected_posts = [
        'https://x.com/thsottiaux/status/2138705110570336332',
        'https://x.com/thsottiaux/status/2138488687654748540',
        'https://x.com/thsottiaux/status/2138708920264990785',
    ] if n == '62' else []
    if n == '63':
        expected_posts = ['https://x.com/Zoho/status/2138343369256706460']
        assert items[-1].select_one('a.original')['href'] == expected_posts[0]
    if n == '64':
        expected_posts = [
            'https://x.com/AnthropicAI/status/2138823724597948788',
        ]
    if n == '65':
        expected_posts = [
            'https://x.com/GennaBain/status/2138012553863446999',
            'https://x.com/TwitchSupport/status/2138333354718314942',
        ]
    if n == '66':
        expected_posts = [
            'https://x.com/dhh/status/2139015616312861131',
            'https://x.com/dhh/status/2139017003025432986',
        ]
    if n == '67':
        expected_posts = [
            'https://x.com/pdiscoveryio/status/2138892406829502831',
            'https://x.com/pdiscoveryio/status/2138898417078419763',
            'https://x.com/pdiscoveryio/status/2139125357022466345',
        ]
    assert [u for u in outbound if urlsplit(u).hostname == 'x.com'] == expected_posts, n
    if n == '62':
        assert [item.select_one('a.original')['href'] for item in items[:len(expected_posts)]] == expected_posts
    checked_html = html
    for post in expected_posts:
        checked_html = checked_html.replace(post, '', 1)
    assert not any(x in checked_html.lower() for x in ['mercurynews.com/','//x.com/','fortune.com/','nytimes.com/','?share=']),n
assert seen==set(clips)
print(f'PASS: {len(rows)} local receipt targets; {len(seen)} credited excerpts, {len(external)} optional originals; {local_only} citations kept on-site only.')
