"""Writes this website in every language.

    python tools/build_pages.py            write the pages
    python tools/build_pages.py --check    change nothing; fail when a page is not what the languages make of it

index.html, the English page, is the template of every other one, and languages/<code>.properties holds the words
(README.md, "The languages"). In index.html:

    data-i18n="key"              the element's text is that key's. Icons, data-i18n-keep and elements with a key of
                                 their own, before or after the text, stay where they are.
    data-i18n-attr="alt=key"     the attribute's value is that key's; several are separated by ";".
    data-i18n-part="name"        the element stands where the text says {name}.
    data-app-link="crypten"      a link to that app's website, which gets the page's language.
    <!-- alternates:start/end    the links that tell a search engine where the page is in every language.
    <!-- languages:start/end     the language menu.

On the Thai page the words of languages/th-TH.whole.txt are held together, each in an element of the class "whole", so
that no browser ends a line inside one.

Standard library only.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://obi-tirips.github.io/profile/"
ENGLISH = "en-US"

# Code, name in English, own name: Crypten's languages in Crypten's order, which is the menu's.
LANGUAGES = [
    ("ar", "Arabic", "العربية"),
    ("bn-BD", "Bengali", "বাংলা"),
    ("zh-CN", "Chinese", "简体中文"),
    ("nl-NL", "Dutch", "Nederlands"),
    ("en-US", "English", "English"),
    ("fi-FI", "Finnish", "Suomi"),
    ("fr-FR", "French", "Français"),
    ("de-DE", "German", "Deutsch"),
    ("el-GR", "Greek", "Ελληνικά"),
    ("hi-IN", "Hindi", "हिन्दी"),
    ("hu-HU", "Hungarian", "Magyar"),
    ("id-ID", "Indonesian", "Bahasa Indonesia"),
    ("it-IT", "Italian", "Italiano"),
    ("ja-JP", "Japanese", "日本語"),
    ("ko-KR", "Korean", "한국어"),
    ("ar-LB", "Lebanese", "اللبنانية"),
    ("nb-NO", "Norwegian", "Norsk bokmål"),
    ("pl-PL", "Polish", "Polski"),
    ("pt-BR", "Portuguese", "Português"),
    ("pt-PT", "Portuguese", "Português"),
    ("ro-RO", "Romanian", "Română"),
    ("ru-RU", "Russian", "Русский"),
    ("es-ES", "Spanish", "Español"),
    ("sv-SE", "Swedish", "Svenska"),
    ("th-TH", "Thai", "ไทย"),
    ("tr-TR", "Turkish", "Türkçe"),
    ("ur-PK", "Urdu", "اردو"),
    ("vi-VN", "Vietnamese", "Tiếng Việt"),
]
RIGHT_TO_LEFT = {"ar", "ar-LB", "ur-PK"}
THAI = "th-TH"

# Keys the page itself does not name: this script uses them.
OWN_KEYS = {"lblLanguage"}

# Thai: any letter or sign; the vowels written before their consonant; the signs that belong to the letter before them;
# and the sign that repeats the word before it.
THAI_LETTER = re.compile("[\u0e00-\u0e7f]")
LEADING = "[\u0e40-\u0e44]"
HANGING = "[\u0e30-\u0e3a\u0e45\u0e47-\u0e4e]"
REPEAT = "\u0e46"

PLACEHOLDER = re.compile(r"\{([a-z][A-Za-z0-9]*)\}")
TAG = re.compile(r"<[^>]*>")
TOKEN = re.compile(r"<!--.*?-->|<![^>]*>|</?[A-Za-z][^>]*>", re.S)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Broken(Exception):
    """What is wrong with a page or a language file, in one sentence."""


# ---- The words ------------------------------------------------------------------------------------------------------

def read_words(code):
    """A language file: one key=value a line; a backslash and n is a line break, two backslashes are one."""
    path = ROOT / "languages" / f"{code}.properties"
    words = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        key, equals, value = line.partition("=")
        where = f"{path.name}:{number}"
        if not equals or not re.fullmatch(r"[a-z]{3}[A-Z][A-Za-z0-9]*", key):
            raise Broken(f"{where}: not key=value: {line[:60]}")
        if key in words:
            raise Broken(f"{where}: {key} is there twice")
        if not value or value != value.strip():
            raise Broken(f"{where}: {key} is empty, or has a space at an end")
        if re.search(r"\\(?![n\\])", value.replace("\\\\", "")):
            raise Broken(f"{where}: {key} has a backslash before something else than n")
        words[key] = re.sub(r"\\(.)", lambda m: "\n" if m.group(1) == "n" else m.group(1), value)
    return words


def compare(code, words, english):
    """Every language has English's keys in English's order, and in each value English's tags and parts."""
    if list(words) != list(english):
        missing, extra = [k for k in english if k not in words], [k for k in words if k not in english]
        raise Broken(f"{code}: missing {missing}, unknown {extra}" if missing or extra
                     else f"{code}: the keys are not in English's order")
    for key, value in words.items():
        if sorted(TAG.findall(value)) != sorted(TAG.findall(english[key])):
            raise Broken(f"{code}: {key} has other tags than English")
        if sorted(PLACEHOLDER.findall(value)) != sorted(PLACEHOLDER.findall(english[key])):
            raise Broken(f"{code}: {key} has other parts in braces than English")
        if code in RIGHT_TO_LEFT and re.match(r"[A-Za-z]", TAG.sub("", value)):
            raise Broken(f"{code}: {key} starts with a Latin word, so a browser would lay it out left to right")


class Whole:
    """The Thai words no line may end inside of, languages/th-TH.whole.txt: one a line, "#" before a comment."""

    PATH = ROOT / "languages" / f"{THAI}.whole.txt"

    def __init__(self):
        self.words = [line for line in read(self.PATH).splitlines() if line and not line.startswith("#")]
        if self.words != sorted(set(self.words)):
            raise Broken(f"{self.PATH.name}: a word is there twice, or out of order")
        longest = "|".join(re.escape(word) for word in sorted(self.words, key=len, reverse=True))
        self.pattern = re.compile(f"(?<!{LEADING})(?:{longest})(?!{HANGING})")
        self.held = set()

    def hold(self, value):
        """A text with each of the words in an element that stays on one line: no sign in the text, which a visitor
        would copy. A line may end beside it where more Thai stands there, as a browser that does not know the word may
        not see its end either. And all of the text is one element: laid out as a row, beside an icon, each held word
        would else be an item of its own, with a gap on either side."""
        pieces, last = [], 0
        for found in self.pattern.finditer(value):
            start, end = found.span()
            self.held.add(found.group())
            whole = f'<span class="whole">{found.group()}</span>'
            if (start, end) == (0, len(value)):
                return whole
            pieces += [value[last:start],
                       "<wbr>" if start > last and THAI_LETTER.match(value[start - 1]) else "",
                       whole,
                       "<wbr>" if THAI_LETTER.match(value[end:]) and value[end] != REPEAT else ""]
            last = end
        return "<span>" + "".join(pieces) + value[last:] + "</span>" if last else value


# ---- The page, as a tree that writes back exactly what was read -----------------------------------------------------

class Element:
    def __init__(self, tag):
        self.name = re.match(r"<([A-Za-z0-9]+)", tag).group(1).lower()
        self.tag = tag
        self.children = []
        self.end = ""

    def attribute(self, name):
        found = re.search(rf'\s{re.escape(name)}="([^"]*)"', self.tag)
        return found.group(1) if found else None

    def has(self, name):
        return re.search(rf"\s{re.escape(name)}(?=[\s=>/])", self.tag) is not None

    def set(self, name, value):
        """Gives an attribute it already has another value."""
        escaped = value.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")
        self.tag, times = re.subn(rf'(\s{re.escape(name)}=")[^"]*"', lambda m: m.group(1) + escaped + '"', self.tag)
        if times != 1:
            raise Broken(f"{times} times {name} in {self.tag[:80]}")

    def write(self):
        return self.tag + "".join(c if isinstance(c, str) else c.write() for c in self.children) + self.end

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Element):
                yield from child.walk()


def parse(html):
    root = Element("<page>")
    root.tag = ""
    stack, at = [root], 0
    for token in TOKEN.finditer(html):
        if token.start() > at:
            stack[-1].children.append(html[at:token.start()])
        text, at = token.group(), token.end()
        if text.startswith("<!"):
            stack[-1].children.append(text)
        elif text.startswith("</"):
            name = text[2:-1].strip().lower()
            if stack[-1].name != name:
                raise Broken(f"</{name}> closes <{stack[-1].name}>")
            stack.pop().end = text
        else:
            element = Element(text)
            stack[-1].children.append(element)
            if element.name not in VOID and not text.endswith("/>"):
                stack.append(element)
    if len(stack) != 1:
        raise Broken(f"<{stack[-1].name}> is never closed")
    root.children.append(html[at:])
    return root


def fill(element, value, key):
    """Puts a text into an element, between the icons and the elements that keep their place."""
    def stays(child):
        if isinstance(child, str):
            return not child.strip()
        return child.name == "svg" or child.has("data-i18n-keep") \
            or (child.has("data-i18n") and not child.has("data-i18n-part"))

    children = element.children
    first, last = 0, len(children)
    while first < last and stays(children[first]):
        first += 1
    while last > first and stays(children[last - 1]):
        last -= 1
    if first == last:
        raise Broken(f"{key}: its element has no text")
    middle = children[first:last]
    before = re.match(r"\s*", middle[0]).group() if isinstance(middle[0], str) else ""
    after = re.search(r"\s*$", middle[-1]).group() if isinstance(middle[-1], str) else ""
    parts = {}
    for child in middle:
        if isinstance(child, Element):
            for inner in child.walk():
                if inner.has("data-i18n-part"):
                    parts[inner.attribute("data-i18n-part")] = inner
    named = PLACEHOLDER.findall(value)
    if sorted(named) != sorted(parts):
        raise Broken(f"{key}: the page has the parts {sorted(parts)}, the text {sorted(named)}")
    filled = [before]
    for index, piece in enumerate(PLACEHOLDER.split(value)):
        filled.append(parts[piece] if index % 2 else piece.replace("&", "&amp;"))
    element.children = children[:first] + filled + [after] + children[last:]


# ---- One page -------------------------------------------------------------------------------------------------------

def address(code):
    return BASE if code == ENGLISH else f"{BASE}{code}/"


def between(html, name, lines):
    """Writes what stands between two marks, indented like them."""
    found = re.search(rf"^([ \t]*)(<!-- {name}:start[^>]*-->)\n.*?^[ \t]*<!-- {name}:end -->", html, re.S | re.M)
    if not found:
        raise Broken(f"index.html has no marks for {name}")
    indent = found.group(1)
    block = "".join(f"{indent}{line}\n" for line in [found.group(2), *lines, f"<!-- {name}:end -->"])
    return html[:found.start()] + block.rstrip("\n") + html[found.end():]


def alternates():
    links = [(code, address(code)) for code, _, _ in LANGUAGES] + [("x-default", BASE)]
    return [f'<link rel="alternate" hreflang="{code}" href="{url}">' for code, url in links]


def menu(code, words):
    label = words["lblLanguage"]
    lines = ['<details class="language-menu" data-language-menu>',
             f'  <summary class="icon-button language-toggle" aria-label="{label}" title="{label}">',
             '    <svg class="glyph" aria-hidden="true"><use href="#g-globe"/></svg>'
             f'<span class="language-code">{code}</span>',
             "  </summary>",
             '  <ul class="language-list">']
    up = "" if code == ENGLISH else "../"
    for other, english, own in LANGUAGES:
        href = (up or "./") if other == ENGLISH else f"{up}{other}/"
        current = ' aria-current="true"' if other == code else ""
        lines.append(f'    <li><a dir="ltr" href="{href}" hreflang="{other}" data-language="{other}"{current}>'
                     f'{english} {other} - <span lang="{other}">{own}</span> {other}</a></li>')
    return [*lines, "  </ul>", "</details>"]


def page(template, code, words, whole):
    """The page in one language, and the keys it took."""
    tree = parse(template)
    used = set(OWN_KEYS)

    def word(key):
        if key not in words:
            raise Broken(f"index.html asks for {key}, which no language has")
        used.add(key)
        return words[key]

    for element in list(tree.walk()):
        if element.name == "html":
            element.set("lang", code)
            element.set("dir", "rtl" if code in RIGHT_TO_LEFT else "ltr")
        if element.has("data-i18n"):
            key = element.attribute("data-i18n")
            # The page's title would show an element's tag.
            held = code == THAI and element.name != "title"
            fill(element, whole.hold(word(key)) if held else word(key), key)
        for pair in filter(None, (element.attribute("data-i18n-attr") or "").split(";")):
            name, _, key = pair.partition("=")
            element.set(name, word(key))
        app = element.attribute("data-app-link")
        if app:
            anchor = element.attribute("href").partition("#")[2]
            site = f"https://obi-tirips.github.io/{app}/" + ("" if code == ENGLISH else f"{code}/")
            element.set("href", site + (f"#{anchor}" if anchor else ""))
    html = tree.write()
    if code != ENGLISH:
        html = re.sub(r'(\s(?:href|src)=")(?=(?:css|js|img)/)', r"\1../", html)
    html = between(html, "alternates", alternates())
    return between(html, "languages", menu(code, words)), used


def theme_script():
    """js/theme.js with the codes of the languages, which it chooses the visitor's from."""
    path = ROOT / "js/theme.js"
    codes = ", ".join(f'"{code}"' for code, _, _ in LANGUAGES)
    text, times = re.subn(r"(// languages:start[^\n]*\n)[^\n]*(\n\s*// languages:end)",
                          lambda m: f"{m.group(1)}    const LANGUAGES = [{codes}];{m.group(2)}",
                          read(path))
    if times != 1:
        raise Broken("js/theme.js has no marks for the languages")
    return path, text


def read(path):
    return path.read_text(encoding="utf-8")


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    english = read_words(ENGLISH)
    template = read(ROOT / "index.html")
    whole = Whole()
    files = [theme_script()]
    for code, _, _ in LANGUAGES:
        words = read_words(code)
        compare(code, words, english)
        html, used = page(template, code, words, whole)
        if used != set(words):
            raise Broken(f"no text of the page uses {sorted(set(words) - used)}")
        files.append((ROOT / "index.html" if code == ENGLISH else ROOT / code / "index.html", html))
    if whole.held != set(whole.words):
        raise Broken(f"{whole.PATH.name}: no text of the page has {sorted(set(whole.words) - whole.held)}")
    known = {whole.PATH.name, *(f"{code}.properties" for code, _, _ in LANGUAGES)}
    stray = [p.name for p in (ROOT / "languages").iterdir() if p.name not in known]
    if stray:
        raise Broken(f"languages/ holds {stray}, which no page is made from")

    changed = [(path, text) for path, text in files if not path.exists() or read(path) != text]
    for path, text in changed:
        if not check:
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        print("differs" if check else "written", path.relative_to(ROOT).as_posix())
    print(f"{len(LANGUAGES)} languages, {len(english)} texts each: "
          + ("every page is current" if not changed
             else f"{len(changed)} files " + ("differ, run tools/build_pages.py" if check else "written")))
    return 1 if check and changed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Broken as problem:
        sys.exit(f"build_pages: {problem}")
