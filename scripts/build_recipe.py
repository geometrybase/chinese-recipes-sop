#!/usr/bin/env python3
"""Validate recipe data, render print cards, and optionally export verified A4 PDF."""
import argparse
import base64
import json
import math
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from decimal import Decimal
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CARDS_PER_PAGE = 4
WEEKDAY_DIRECTORIES = {
    "unassigned": "00-unassigned",
    "monday": "01-monday",
    "tuesday": "02-tuesday",
    "wednesday": "03-wednesday",
    "thursday": "04-thursday",
    "friday": "05-friday",
    "saturday": "06-saturday",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sanitize_filename_part(value):
    if not isinstance(value, str):
        raise ValueError("Filename parts must be text")
    cleaned = "".join(char for char in value if char not in '<>:"/\\|?*' and not unicodedata.category(char).startswith("C")).strip(" .")
    if not cleaned:
        raise ValueError("Filename part is empty after removing unsafe characters")
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", cleaned.split(".", 1)[0], re.I):
        cleaned = "_" + cleaned
    return cleaned


def pdf_filename(recipe, kitchen):
    """Return a safe PDF basename using the household's naming labels."""
    try:
        naming = kitchen["confirmed"]["delivery"]["pdf_naming"]
        separator, extension = naming["separator"], naming["extension"]
        weekday = naming["weekday_labels"][recipe["weekday"]]
        meal = naming["meal_labels"].get(recipe["meal"], recipe["meal"]) if recipe.get("meal") else naming["missing_meal_label"]
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("Missing PDF naming configuration or weekday label in kitchen.confirmed.delivery.pdf_naming") from error
    if not isinstance(separator, str) or not isinstance(extension, str) or extension.lower() != ".pdf":
        raise ValueError("PDF naming requires a text separator and a .pdf extension")
    short_name = recipe["short_name_zh"] if "short_name_zh" in recipe else recipe["title_zh"].split("·", 1)[0].strip()
    stem = separator.join(sanitize_filename_part(part) for part in [weekday, meal, short_name])
    return sanitize_filename_part(stem) + extension


def recipe_directory_name(recipe, kitchen):
    """Keep the recipe ID while adding the configured English meal prefix."""
    try:
        naming = kitchen["confirmed"]["menu_schedule"]["recipe_directory_naming"]
        recipe_id = recipe["id"]
        meal = recipe.get("meal")
        prefix = naming["meal_prefixes"][meal] if meal else naming["missing_meal_prefix"]
        pattern = naming["pattern"]
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("Missing recipe directory naming configuration or meal prefix") from error
    if not isinstance(recipe_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", recipe_id):
        raise ValueError("Recipe ID must use lowercase English letters, digits and hyphens")
    if not isinstance(prefix, str) or not isinstance(pattern, str):
        raise ValueError("Recipe directory pattern and meal prefix must be text")
    try:
        name = pattern.format(meal_prefix=prefix, id=recipe_id)
    except (KeyError, ValueError, AttributeError, IndexError) as error:
        raise ValueError("Recipe directory pattern must use {meal_prefix} and {id}") from error
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("Recipe directory name must be a safe English basename")
    return name


def project_file(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing file or path outside project: {relative}")
    return path


def duration(seconds):
    minutes, seconds = divmod(seconds, 60)
    return " ".join(part for part in [f"{minutes} min" if minutes else "", f"{seconds} sec" if seconds else ""] if part)


def ingredient_amount(item):
    quantity, unit = item["quantity"], item["unit"]
    if unit == "pieces" and item.get("pantry_id") == "garlic":
        unit = "cloves"
    if quantity == 1:
        unit = {"pieces": "piece", "packs": "pack", "halves": "half", "cloves": "clove"}.get(unit, unit)
    return f"{quantity:g} {unit}"


def card_sources(card):
    return card["source_keys"] if "source_keys" in card else [card["source_key"]]


def visual_page_sizes(recipe):
    count = len(recipe.get("visual_cards", []))
    if "visual_page_sizes" in recipe:
        sizes = recipe["visual_page_sizes"]
        if not isinstance(sizes, list) or not sizes or any(type(size) is not int or size < 1 for size in sizes):
            raise ValueError("visual_page_sizes must contain positive integers")
        if sum(sizes) != count:
            raise ValueError(f"visual_page_sizes totals {sum(sizes)} but there are {count} visual cards")
        return sizes
    return [min(DEFAULT_CARDS_PER_PAGE, count - index) for index in range(0, count, DEFAULT_CARDS_PER_PAGE)]


def validate_visual_cards(recipe, recipe_path):
    photos = []
    if "visual_cards" in recipe:
        visual_page_sizes(recipe)
        expected_keys = [f"{kind}:{index}" for kind, field in [("prep", "prep_steps"), ("step", "steps")] for index in range(1, len(recipe[field]) + 1)]
        actual_keys = [key for card in recipe["visual_cards"] for key in card_sources(card)]
        expected, actual = Counter(expected_keys), Counter(actual_keys)
        if actual != expected:
            raise ValueError(f"Visual cards must cover every prep/step exactly once; missing: {list((expected - actual).elements())}; extra/duplicate: {list((actual - expected).elements())}")
        if actual_keys != expected_keys:
            raise ValueError("Visual cards must preserve the order of prep steps followed by cooking steps")
        for card in recipe["visual_cards"]:
            for field in ("photo", "diagram"):
                if field in card:
                    photos.append((f"{card['title']} {field}", card[field]))
    if "reference_photo" in recipe:
        photos.append(("Reference photo", recipe["reference_photo"]))
    if "final_photo" in recipe:
        photos.append(("Final photo", recipe["final_photo"]))
    dimensions = {}
    for label, photo in photos:
        path = project_file(photo["path"])
        if not path.is_relative_to(recipe_path.resolve().parent / "images"):
            raise ValueError(f"{label}: photo must be inside this recipe's images directory")
        if path not in dimensions:
            with path.open("rb") as source:
                header = source.read(24)
            if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
                raise ValueError(f"Photos must be PNG files with an IHDR header: {photo['path']}")
            dimensions[path] = (int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big"))
        if dimensions[path] != (photo["width"], photo["height"]):
            raise ValueError(f"{label}: declared photo dimensions do not match PNG {dimensions[path]}")
        if "crop" not in photo:  # A companion diagram is always displayed in full.
            continue
        crop = photo["crop"]
        if not all(math.isfinite(value) for value in crop.values()) or crop["x"] + crop["width"] > photo["width"] or crop["y"] + crop["height"] > photo["height"]:
            raise ValueError(f"{label}: crop must fit inside its source photo")
        for index, overlay in enumerate(photo.get("overlays", []), 1):
            if not all(math.isfinite(overlay[key]) for key in ["x", "y", "width", "height"]) or overlay["x"] + overlay["width"] > crop["width"] or overlay["y"] + overlay["height"] > crop["height"]:
                raise ValueError(f"{label}: overlay {index} must fit inside its crop")


def validate_schedule(recipe, recipe_path, menu, kitchen):
    expected = ROOT / "recipes" / WEEKDAY_DIRECTORIES[recipe["weekday"]] / recipe_directory_name(recipe, kitchen) / "recipe.json"
    if recipe_path.resolve() != expected:
        raise ValueError(f"Recipe weekday/id/meal require path: {expected.relative_to(ROOT)}")
    if not isinstance(menu, dict) or menu.get("recurrence") != "weekly":
        raise ValueError("Weekly menu recurrence must be 'weekly'")
    days = menu.get("days")
    scheduled_days = set(WEEKDAY_DIRECTORIES) - {"unassigned"}
    if not isinstance(days, list) or len(days) != len(scheduled_days):
        raise ValueError("Weekly menu must contain Monday through Saturday exactly once")
    seen = set()
    registered = set()
    for day in days:
        if not isinstance(day, dict):
            raise ValueError("Weekly menu day must be an object")
        weekday = day.get("weekday")
        if not isinstance(weekday, str) or weekday not in scheduled_days or weekday in seen:
            raise ValueError("Weekly menu must contain Monday through Saturday exactly once")
        seen.add(weekday)
        directory = f"recipes/{WEEKDAY_DIRECTORIES[weekday]}"
        if day.get("directory") != directory:
            raise ValueError(f"Weekly menu {weekday}: directory must be {directory}")
        paths = day.get("recipes")
        if not isinstance(paths, list) or not all(isinstance(path, str) for path in paths):
            raise ValueError(f"Weekly menu {weekday}: recipes must be a list of project-relative paths")
        for relative in paths:
            match = re.fullmatch(re.escape(directory) + r"/([a-z0-9]+(?:-[a-z0-9]+)*)/recipe\.json", relative)
            if not match:
                raise ValueError(f"Weekly menu {weekday}: recipe path must be {directory}/<recipe-directory>/recipe.json: {relative}")
            if relative in registered:
                raise ValueError(f"Weekly menu has a duplicate recipe: {relative}")
            registered.add(relative)
            listed_path = project_file(relative)
            listed = read_json(listed_path)
            if not isinstance(listed, dict) or listed.get("weekday") != weekday:
                raise ValueError(f"Weekly menu {weekday}: recipe weekday does not match {relative}")
            listed_directory = recipe_directory_name(listed, kitchen)
            if listed_directory != match[1] or listed_path != ROOT / directory / listed_directory / "recipe.json":
                raise ValueError(f"Weekly menu {weekday}: recipe id/meal do not match directory in {relative}")
    relative = recipe_path.resolve().relative_to(ROOT).as_posix()
    if recipe["weekday"] != "unassigned" and relative not in registered:
        raise ValueError(f"Scheduled recipe is missing from weekly menu: {relative}")


def validate(recipe, kitchen, recipe_path):
    schema = read_json(ROOT / "templates/recipe.schema.json")
    errors = sorted(Draft202012Validator(schema).iter_errors(recipe), key=lambda err: str(list(err.path)))
    if errors:
        raise ValueError("\n".join(f"{'/'.join(map(str, err.path))}: {err.message}" for err in errors))
    validate_schedule(recipe, recipe_path, read_json(ROOT / "context/weekly-menu.json"), kitchen)
    ingredients = {item["id"]: item for item in recipe["ingredients"]}
    if len(ingredients) != len(recipe["ingredients"]):
        raise ValueError("Ingredient IDs must be unique")
    totals = {key: Decimal(0) for key in ingredients}
    portions = {key: Counter() for key in ingredients}
    for index, step in enumerate(recipe["steps"], 1):
        for use in step["uses"]:
            key = use["ingredient_id"]
            if key not in ingredients:
                raise ValueError(f"Step {index}: unknown ingredient {key}")
            ingredient = ingredients[key]
            if ingredient["unit"] == "pieces" and "quantity" in use and Decimal(str(use["quantity"])) % 1:
                raise ValueError(f"Step {index}: {key} must use a whole number of pieces")
            if "portions" in ingredient:
                if use.get("portion") not in ingredient["portions"]:
                    raise ValueError(f"Step {index}: use a named portion of {key}")
                portions[key][use["portion"]] += 1
            else:
                if "quantity" not in use:
                    raise ValueError(f"Step {index}: {key} requires a numeric quantity")
                totals[key] += Decimal(str(use["quantity"]))
    for key, item in ingredients.items():
        if item["quantity"] == 0 and "portions" in item:
            raise ValueError(f"{key}: a zero amount cannot have portions to add")
        if "portions" in item:
            if portions[key] != Counter(item["portions"]):
                raise ValueError(f"{key}: use every named portion exactly once")
        elif totals[key] != Decimal(str(item["quantity"])):
            raise ValueError(f"{key}: steps use {totals[key]}, ingredient total is {item['quantity']}")
    pantry = {item["id"] for item in kitchen["confirmed"]["pantry"]}
    unconfirmed = [item["name"] for item in ingredients.values() if item["kind"] == "pantry" and item["pantry_id"] not in pantry]
    if unconfirmed and not recipe["assumptions"]:
        raise ValueError("Unconfirmed pantry ingredients require visible assumptions: " + ", ".join(unconfirmed))
    prose = json.dumps({key: recipe[key] for key in ["ingredients", "prep_steps", "steps", "seasoning_note"]}, ensure_ascii=False)
    if re.search(r"适量|少许|\bto taste\b|\ba pinch\b|\bas needed\b", prose, re.I):
        raise ValueError("Replace vague quantities with measured amounts")
    warnings = []
    if unconfirmed:
        warnings.append("Unconfirmed pantry ingredients: " + ", ".join(unconfirmed))
    if kitchen["unknown"].get("scale_resolution_g") is None:
        warnings.append("Home scale resolution has not been confirmed")
    if recipe["status"] == "approved":
        approval = recipe["approval"]
        if recipe["assumptions"] or unconfirmed:
            raise ValueError("Approved recipes must resolve assumptions and pantry gaps")
        if not approval or approval["recipe_version"] != recipe["version"]:
            raise ValueError("Approved recipes require a trial record for the current version")
        project_file(approval["trial_log"])
        if kitchen["unknown"].get("scale_resolution_g") is None:
            raise ValueError("Confirm scale resolution before approving measured seasoning")
    else:
        warnings.append("Recipe has not been approved through a household cooking trial")
        if not recipe["assumptions"]:
            raise ValueError("Draft/trial recipes must display their pending assumptions or calibration notes")
    image_path = project_file(recipe["image"]["path"])
    if not image_path.is_relative_to(recipe_path.resolve().parent / "images"):
        raise ValueError("Recipe image must be inside this recipe's images directory")
    validate_visual_cards(recipe, recipe_path)
    return warnings


def render(recipe):
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), undefined=StrictUndefined, autoescape=select_autoescape(default=True))
    env.filters["number"] = lambda value: f"{value:g}"
    env.filters["ingredient_amount"] = ingredient_amount
    env.filters["duration"] = duration
    assets = {}

    def photo_asset_id(photo):
        path = project_file(photo["path"])
        if path not in assets:
            assets[path] = {"id": f"photo-{len(assets) + 1}", "uri": "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode(), "width": photo["width"], "height": photo["height"]}
        return assets[path]["id"]

    reference_photo = recipe.get("reference_photo")
    if reference_photo is not None:
        reference_photo = {**reference_photo, "asset_id": photo_asset_id(reference_photo)}
    final_photo = recipe.get("final_photo")
    if final_photo is not None:
        final_photo = {**final_photo, "asset_id": photo_asset_id(final_photo)}
    phase_totals = {phase: sum(step["seconds"] for step in recipe["steps"] if step.get("phase", "cook") == phase) for phase in ["cook", "marinate", "steam"]}
    context = dict(
        recipe=recipe,
        prep_time=duration(sum(step["seconds"] for step in recipe["prep_steps"])),
        cook_time=duration(sum(step["seconds"] for step in recipe["steps"])),
        phase_totals=phase_totals,
        reference_photo=reference_photo,
        final_photo=final_photo,
    )
    if "visual_cards" in recipe:
        cards = []
        for card in recipe["visual_cards"]:
            rendered_card = {**card, "source_keys": card_sources(card)}
            if "photo" in card:
                rendered_card["asset_id"] = photo_asset_id(card["photo"])
            if "diagram" in card:
                rendered_card["diagram_id"] = photo_asset_id(card["diagram"])
            cards.append(rendered_card)
        pages = []
        offset = 0
        for size in visual_page_sizes(recipe):
            pages.append(cards[offset:offset + size])
            offset += size
        return env.get_template("visual-recipe.html.j2").render(**context, pages=pages, photo_assets=list(assets.values()))
    image_path = project_file(recipe["image"]["path"])
    mime = mimetypes.guess_type(image_path.name)[0]
    if mime not in {"image/svg+xml", "image/png", "image/jpeg", "image/webp"}:
        raise ValueError("Unsupported image type")
    return env.get_template("recipe.html.j2").render(
        **context,
        photo_assets=list(assets.values()),
        image_uri=f"data:{mime};base64," + base64.b64encode(image_path.read_bytes()).decode(),
        image_label={"diagram": "Preparation diagram", "photo": "Photo reference", "ai_illustration": "AI-generated photo-style reference", "edited_photo": "Edited source photos · pumpkin substituted"}[recipe["image"]["kind"]],
    )


def export_pdf(html_path, output_path, expected_pages=1):
    if not isinstance(expected_pages, int) or expected_pages < 1:
        raise ValueError("Expected PDF page count must be a positive integer")
    browser = next((shutil.which(name) for name in ["google-chrome", "chromium", "chromium-browser"] if shutil.which(name)), None)
    if not browser:
        raise ValueError("PDF requires Chrome/Chromium. Open HTML and use Print > A4 > 100% > no headers/footers.")
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        raise ValueError("Install poppler-utils (pdfinfo) to verify A4 page count and size")
    with tempfile.TemporaryDirectory(prefix="recipe-print-") as temporary:
        pending = Path(temporary) / "recipe.pdf"
        command = [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--disable-dev-shm-usage", f"--user-data-dir={temporary}/browser", f"--print-to-pdf={pending}", html_path.as_uri()]
        result = subprocess.run(command, capture_output=True, text=True, timeout=60)
        if result.returncode or not pending.exists():
            raise ValueError("Browser PDF export failed: " + result.stderr[-1800:])
        info = subprocess.run([pdfinfo, "-f", "1", "-l", str(expected_pages), str(pending)], check=True, capture_output=True, text=True).stdout
        page_count = re.search(r"^Pages:\s+(\d+)", info, re.M)
        sizes = re.findall(r"^Page\s+\d+ size:\s+([\d.]+) x ([\d.]+) pts", info, re.M)
        if not page_count or int(page_count[1]) != expected_pages:
            actual = page_count[1] if page_count else "unknown"
            raise ValueError(f"Expected {expected_pages} A4 page(s), got {actual}. Rework layout while preserving every step and readable text. Previous PDF was not replaced.")
        if len(sizes) != expected_pages or any(abs(float(width) - 595.276) > 2 or abs(float(height) - 841.89) > 2 for width, height in sizes):
            raise ValueError("Every PDF page must be portrait A4")
        shutil.copyfile(pending, output_path)
        # Remove obsolete page previews only; keep all source/step images in images/.
        (output_path.parent / "preview.png").unlink(missing_ok=True)
        for stale in output_path.parent.glob("preview-*.png"):
            if re.fullmatch(r"preview-\d+\.png", stale.name) and stale.is_file():
                stale.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    parser.add_argument("--check", action="store_true", help="Validate data only; no rendering")
    parser.add_argument("--pdf", action="store_true", help="Export a verified A4 PDF; retain HTML, without page PNG previews")
    args = parser.parse_args()
    if args.check and args.pdf:
        parser.error("Choose --check or --pdf, not both")
    recipe_path = args.recipe.resolve()
    recipe = read_json(recipe_path)
    kitchen = read_json(ROOT / "context/kitchen.json")
    warnings = validate(recipe, kitchen, recipe_path)
    print("PASS: structure, weekday/menu paths, ingredient use totals/portions, project paths and status requirements")
    print("NOTE: prose consistency, taste, cooking results and image accuracy require human review")
    for warning in warnings:
        print("NOTE:", warning)
    if args.check:
        return
    output = recipe_path.parent
    html_path = output / "card.html"
    html_path.write_text(render(recipe), encoding="utf-8")
    print("HTML:", html_path)
    if args.pdf:
        pdf_path = output / pdf_filename(recipe, kitchen)
        expected_pages = len(visual_page_sizes(recipe)) if "visual_cards" in recipe else 1
        export_pdf(html_path, pdf_path, expected_pages)
        print("PDF: ", pdf_path, f"(verified: {expected_pages} page(s), A4)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
