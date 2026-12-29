# Obi Tirips

The website of Obi Tirips, guardian of freedom: private, free software for Android, Windows and Linux.

This repository holds that website, <https://obi-tirips.github.io/profile/>: one static page in 28 languages, of its own
few files. It sets no cookies, runs no trackers and loads nothing from anyone else.

## The projects

| Project | What it is |
|---|---|
| [Crypten](https://obi-tirips.github.io/crypten/) | File and folder encryption, on your own device |
| [Crypten Notes](https://obi-tirips.github.io/crypten-notes/) | Notes and pictures, encrypted on your own device |
| [Crypten Wallet Organizer](https://obi-tirips.github.io/crypten-wallet-organizer/) | Every wallet secret, in one encrypted workspace |

## The files

| File | What it holds |
|---|---|
| `index.html` | the page in English, and the template of every other language's |
| `ar/`, `bn-BD/`, … | the page in the other 27 languages, written by `tools/build_pages.py`: never edited by hand |
| `languages/` | every word of the page, a file per language |
| `tools/build_pages.py` | writes the pages from `index.html` and `languages/` (Python 3, nothing to install) |
| `css/site.css` | its look, dark and light, from 320 pixels wide up |
| `js/theme.js` | the theme and the visitor's language, chosen before the page is first drawn |
| `js/site.js` | the sky, the menus, the tabs, copying and the theme switch; the page can be read without it |
| `js/qr.js` | the donation addresses as QR codes, drawn on the page |
| `img/` | the pictures |

To look at it, open it through any local web server, for example `python -m http.server` in this folder.

## The languages

On the English page, the language chosen in the menu before, or else the first of the browser's languages that the page
is in, opens that language's page. A page in another language is never left by itself. The choice stays in the browser.

To change a word, change it in `languages/<code>.properties`, for the English page too, then write the pages:

```
python tools/build_pages.py            # write the pages
python tools/build_pages.py --check    # change nothing; fail when a page is not up to date
```

A language file is UTF-8, one `key=value` a line, `#` before a comment. The script refuses what breaks these rules:

- Every file has the same keys as `en-US.properties`, in the same order, and the page uses each of them.
- `\n` is a line break, `\\` a backslash. `&` is written as it is.
- A value has the tags (`<strong>`, `<br>`, `<span class="…">`) and the parts in braces (`{contact}`) that English has,
  and no space at either end.
- In Arabic, Lebanese and Urdu no value starts with a Latin word: a browser would lay the text out from left to right.

To change the page itself, change `index.html` and write the pages again. The top of the script says how the page names
its words.
