"""Exercise a generated edition in Chromium using only local files."""
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from dates import archive_order

if not __debug__:
    raise SystemExit('Run checks without Python optimization')
root = Path(__file__).resolve().parents[1]
site = (root / sys.argv[1]).resolve(strict=True)
rows = archive_order(json.loads((root / 'site-src/cases.json').read_text())['cases'])
base = 'https://archive.test/'


def respond(route):
    url = urlsplit(route.request.url)
    target = (site / url.path.lstrip('/')).resolve()
    if target.is_dir():
        target = (target / 'index.html').resolve()
    if url.netloc != 'archive.test' or not target.is_relative_to(site) or not target.is_file():
        route.abort()
        return
    route.fulfill(path=target)


with sync_playwright() as engine:
    browser = engine.chromium.launch()
    for width, scripts in ((320, False), (390, True), (1280, True)):
        page = browser.new_page(viewport={'width': width, 'height': 900},
                                java_script_enabled=scripts, reduced_motion='reduce')
        page.set_default_timeout(5000)
        page.route('**/*', respond)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('requestfailed', lambda req: errors.append(req.url))
        page.goto(base)
        page.evaluate('document.fonts.ready')
        visible = page.locator('.clip:visible').evaluate_all('(els) => els.map(e => Number(e.dataset.num))')
        assert visible == list(range(1, len(rows)+1))
        labels = page.locator('.clip:visible .meta span:first-child').all_text_contents()
        assert labels == [f"{i:02d} / {r['company']}" for i, r in enumerate(rows, 1)]
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if scripts:
            page.locator('#q').fill('umber finch')
            assert page.locator('.clip:visible').get_attribute('id') == 'anthropic'
            page.locator('#reset').click()
            page.locator('#bingo').click()
            page.locator('.square[data-phrase="missed-the-mark"]').click()
            page.reload()
            actual = page.locator('.clip:visible').evaluate_all('(els) => els.map(e => Number(e.dataset.num))')
            assert actual == [i for i,r in enumerate(rows, 1) if 'missed-the-mark' in r['tags']]
            page.locator('#reset').click()
        page.locator('#meta .receipt').click()
        page.wait_for_url(base + 'case/01/#receipts')
        assert page.locator('#receipts blockquote').count() > 0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert len(page.context.pages) == 1 and not errors, errors
        print(f'PASS: {width}px, JavaScript={scripts}, on-site receipts')
        page.close()
    browser.close()
