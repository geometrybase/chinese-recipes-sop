#!/usr/bin/env python3
"""Build the A4 English study sheets with the same PDF exporter as the recipes."""
from pathlib import Path
from tempfile import TemporaryDirectory

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from build_recipe import ROOT, export_pdf


# Some multi-word entries link to the key ingredient in the phrase.
WORDS = """bok choy|napa cabbage|Savoy cabbage|watercress|edamame|taro|asparagus|carrot
morel|yogurt|chestnut|yolk|star anise|cilantro|wok|spatula|fish slice|ladle|colander|fork
marinate|marinade|slurry|starch|stir-fry|braise|broth
mayonnaise|paprika|cumin|turmeric|basil|thyme|oregano|shallot|cauliflower|zucchini
shiitake mushroom|congee|wonton|salmon|scallop|mussel|avocado|almond|cashew
whisk|sieve|apron|grill|roast|batter|knead|savory|umami|chewy"""
CAMBRIDGE = "https://dictionary.cambridge.org/pronunciation/english/"
LINKS = {word: CAMBRIDGE + word.lower().replace(" ", "-")
         for line in WORDS.splitlines() for word in line.split("|")}
LINKS.update({
    "dried longan": CAMBRIDGE + "longan",
    "soft tofu": CAMBRIDGE + "tofu",
    "silver pomfret": "https://dictionary.cambridge.org/dictionary/english/pomfret",
    "broccolini": "https://en.wiktionary.org/wiki/broccolini#English",
    "hoisin sauce": "https://dictionary.cambridge.org/dictionary/english/hoisin",
    "sesame oil": CAMBRIDGE + "sesame",
    "chicken bouillon powder": CAMBRIDGE + "bouillon",
    "pea shoots": "https://www.trainchinese.com/v2/wordDetails.php?rAp=0&tcLanguage=en&wordId=53451",
    "tender pea tips": "https://en.wiktionary.org/wiki/%E8%B1%86%E8%83%9A",
    "enoki mushrooms": CAMBRIDGE + "enoki",
    "glutinous rice flour": CAMBRIDGE + "glutinous",
    "beef brisket": CAMBRIDGE + "brisket",
    "tsp · teaspoon": CAMBRIDGE + "teaspoon",
    "tbsp · tablespoon": CAMBRIDGE + "tablespoon",
    "sauté": CAMBRIDGE + "saute",
})


def read_pages():
    """# starts a page, ## a group, > a practice line, and ! a two-line layout with a note."""
    pages = []
    seen = set()
    for line in (ROOT / "docs/kitchen-english.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            title, subtitle = line[2:].split("|")
            page = dict(title=title, subtitle=subtitle, groups=[], example=None, count=0, links={}, kind="words")
            pages.append(page)
        elif line.startswith("## "):
            group = dict(name=line[3:], rows=[])
            page["groups"].append(group)
        elif line.startswith("!"):
            page["kind"], page["note"] = line[1:].split("|")
            if page["kind"] not in ("menu", "dialogue"):
                raise ValueError(f"Unknown layout: {line}")
        else:
            en, ipa, zh = line.removeprefix(">").split("|")
            if not (en.strip() and ipa.strip() and zh.strip()) or en in seen:
                raise ValueError(f"Empty field or duplicate entry: {line}")
            seen.add(en)
            if line.startswith(">"):
                page["example"] = (en, ipa, zh)
            else:
                group["rows"].append((en, ipa, zh))
                page["count"] += 1
                if en in LINKS:
                    page["links"][en] = LINKS[en]
    return pages


if __name__ == "__main__":
    pages = read_pages()
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), undefined=StrictUndefined, autoescape=True)
    html = env.get_template("glossary.html.j2").render(pages=pages)
    output = ROOT / "docs/家庭厨房英语词表.pdf"
    with TemporaryDirectory(prefix="glossary-") as folder:
        source = Path(folder) / "study.html"
        source.write_text(html, encoding="utf-8")
        export_pdf(source, output, len(pages))
    print(f"{output} ({len(pages)} A4 pages)")
