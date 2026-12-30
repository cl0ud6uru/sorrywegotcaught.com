"""Regression: one Eastern midnight, a later date, and a pre-publication visitor."""
from pathlib import Path
from datetime import timedelta,datetime,time,timezone
from zoneinfo import ZoneInfo
import sys,json
from playwright.sync_api import sync_playwright
from dates import newest
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'site-src/cases.json').read_text())['cases']
last=newest(data)
assert newest(data[::-1])==last
assert newest(data+[dict(apologyDate=(last+timedelta(days=3)).isoformat(),tags=['backtrack'])])==last
assert newest(data+[dict(apologyDate=(last+timedelta(days=2)).isoformat(),tags=[])])==last+timedelta(days=2)
base=(root/sys.argv[1]/'index.html')
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(timezone_id='Asia/Tokyo')
    moment=datetime.combine(last,time(23,59,52),tzinfo=ZoneInfo('America/New_York')).astimezone(timezone.utc)
    page.clock.install(time=moment)
    page.route('https://example.test/**',lambda route:route.fulfill(path=base.parent/(route.request.url.split('https://example.test/')[1] or 'index.html')))
    page.goto('https://example.test/')
    counter=page.locator('[data-last]')
    assert counter.get_attribute('data-last')==last.isoformat()
    def check(number):
        assert counter.inner_text()==str(number),(counter.inner_text(),number)
        print('OK',page.evaluate('new Date().toISOString()'),number,'days')
    check(0);page.clock.fast_forward(32000);check(1)
    for diff,expect in [(9,9),(-1,0)]:
        page.clock.set_system_time(moment+timedelta(days=diff));page.evaluate("document.dispatchEvent(new Event('visibilitychange'))");check(expect)
    browser.close()
