"""Keep counted dry ingredients explicit without relaxing whole-piece rules."""
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator


SCHEMA = Path(__file__).resolve().parents[1] / "templates" / "recipe.schema.json"


class CountedIngredientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator({
            "$ref": "#/$defs/ingredient",
            "$defs": schema["$defs"],
        })

    def ingredient(self, pantry_id, quantity=8):
        return {
            "id": pantry_id,
            "name": pantry_id.replace("_", " "),
            "quantity": quantity,
            "unit": "pieces",
            "kind": "pantry",
            "pantry_id": pantry_id,
        }

    def test_eight_dried_morels_and_longan_are_valid_counts(self):
        for pantry_id in ("dried_morels", "dried_longan"):
            with self.subTest(pantry_id=pantry_id):
                self.validator.validate(self.ingredient(pantry_id))

    def test_counted_dry_ingredients_require_positive_whole_pieces(self):
        for pantry_id in ("dried_morels", "dried_longan", "dried_wood_ear"):
            for quantity in (0, -1, 0.5, 8.5):
                with self.subTest(pantry_id=pantry_id, quantity=quantity):
                    self.assertFalse(self.validator.is_valid(
                        self.ingredient(pantry_id, quantity)))

    def test_other_pantry_ingredients_do_not_gain_piece_units(self):
        for pantry_id in ("salt", "unknown_dried_ingredient"):
            with self.subTest(pantry_id=pantry_id):
                self.assertFalse(self.validator.is_valid(self.ingredient(pantry_id)))
        missing_id = self.ingredient("dried_morels")
        del missing_id["pantry_id"]
        self.assertFalse(self.validator.is_valid(missing_id))

    def test_existing_counted_ingredients_remain_supported(self):
        self.validator.validate(self.ingredient("dried_wood_ear", 15))
        self.validator.validate(self.ingredient("star_anise", 1))
        fresh = self.ingredient("mushrooms", 8)
        fresh["kind"] = "fresh"
        del fresh["pantry_id"]
        self.validator.validate(fresh)


if __name__ == "__main__":
    unittest.main()
