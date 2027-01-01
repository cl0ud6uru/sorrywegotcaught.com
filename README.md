# [Sorry We Got Caught.](https://sorrywegotcaught.com/)

**Tech’s apologies have a short shelf life. We keep the receipts.**

Each file puts the incident, the apology and the deflection side by side. Pick a stamp to see who else used that line. Start with [the Meta recording](https://sorrywegotcaught.com/case/01/#receipts) or [everyone who missed the mark](https://sorrywegotcaught.com/?bingo=missed-the-mark#archive).

[![The archive front page, with Meta and Anthropic case files, search and Apology Bingo](docs/front-page.png)](https://sorrywegotcaught.com/)

## Run it locally

The build needs Python 3.11+ with time zone data for `America/New_York`. It reads local files and uses the standard library. No database, API keys, Node.js or network requests are needed to build the site.

```sh
git clone https://github.com/cl0ud6uru/sorrywegotcaught.com.git
cd sorrywegotcaught.com
python3 tools/build.py release-local
python3 -m http.server 8000 --bind 127.0.0.1 --directory release-local
```

Open **[localhost:8000](http://127.0.0.1:8000/)**. Stop with `Ctrl+C`. The generator never overwrites an edition: use a new name like `release-local-2` for your next build. Serve the output directory, not the checkout.

## How the archive works

- [Cases](site-src/cases.json) use `number` as a permanent ID for links and anchors. Give each new entry a fresh ID. The archive, case pages and arrows show positions starting at 01, newest first. Adding a case updates those positions without moving any links. Filtering keeps the full archive’s numbering. Ties use the lower permanent ID first, unless a later same-day apology is marked `firstOnSameDay`; month-only entries follow exact dates in that month. The counter measures calendar days in New York since the newest dated apology. A reversal without an explicit apology is marked as a backtrack and doesn't reset it.
- [Receipts](site-src/receipts.json) pair short, attributed excerpts with their cases. Credit-only sources have no outbound URL. Only add `open_url` and a `checked` date after reading the passage signed out on mobile. Don't include full articles, private correspondence or login links.
- The [generator](tools/build.py) writes an index, individual case pages, a sitemap and fingerprinted assets. The archive and receipts work without JavaScript. Search and Apology Bingo run in the browser. Search terms stay out of the URL; bingo filters are shareable.

## Check an edition

Optional development checks use Beautiful Soup and Playwright. These commands assume the `release-local` build above and a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m playwright install chromium --only-shell
python tools/check_edition.py release-local
python tools/check_receipts.py release-local
python tools/clockcheck.py release-local
python tools/browsercheck.py release-local
```

## Suggest a correction or a case

[Open an issue](https://github.com/cl0ud6uru/sorrywegotcaught.com/issues/new) with the case link if available, the public source, the date and the exact wording to check. Distinguish a direct quote from a summary. Stamps group recurring responses; they aren't necessarily verbatim quotes. Please leave out private or identifying information about readers.

## Credits

[Anime.js](assets/anime-LICENSE.txt) is distributed under the MIT license. [Anton](assets/anton-LICENSE.txt) and [Archivo](assets/archivo-LICENSE.txt) are distributed under the SIL Open Font License. Those licenses cover their respective assets, not the archive as a whole. Quoted material belongs to its respective rights holders.
