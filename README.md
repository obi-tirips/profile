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
| [Crypten Authenticator](https://obi-tirips.github.io/crypten-authenticator/) | Two-factor codes, encrypted on your own device |
| [Crypten Password Manager](https://obi-tirips.github.io/crypten-password-manager/) | Usernames, passwords and notes, encrypted on your own device |

## The files

| File | What it holds |
|---|---|
| `index.html` | the page in English, and the template of every other language's |
| `ar/`, `bn-BD/`, … | the page in the other 27 languages, written by `tools/build_pages.py`: never edited by hand |
| `languages/` | every word of the page, a file per language; `th-TH.whole.txt`, the Thai words no line ends inside of |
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

Thai writes no spaces between its words. A browser asks a dictionary where one ends, and ends a line inside a word it
does not know. `languages/th-TH.whole.txt` lists those words of the page, one a line, in order. The script puts each into an
element of the class `whole`, which stays on one line, and `js/site.js` does the same in its short messages. It refuses a
list that is out of order, has a word twice, or has one that no text of the page has. After a change to a Thai text, look at
the page at 320 pixels: if a line ends inside a word, add it. A browser with Chrome's engine also says where a line may end:
`new Intl.v8BreakIterator(["th"], {type: "line"})`.

To change the page itself, change `index.html` and write the pages again. The top of the script says how the page names
its words.
