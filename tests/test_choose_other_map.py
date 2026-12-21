# SPDX-License-Identifier: GPL-3.0-or-later
"""Choosing another HDRI (or sun, or dome) in a tab: its rows are built for the new map, so their title and pencil
are not the old map's, and the values the tab held are read again from the new one instead of being written into
it (the old HDRI's file would have replaced the new one's)."""

import ast
import unittest
from pathlib import Path

from openmanager import model

CARDS = Path(__file__).absolute().parent.parent / "package" / "OpenManager" / "openmanager" / "cards.py"


def calls_in(class_name, method):
    """Names of what a method of cards.py calls (f() and x.f())."""
    tree = ast.parse(CARDS.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for f in node.body:
                if isinstance(f, ast.FunctionDef) and f.name == method:
                    return {
                        n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
                        for n in ast.walk(f)
                        if isinstance(n, ast.Call)
                    }
    raise AssertionError("no %s.%s in cards.py" % (class_name, method))


def corona_bitmap_rows(map_name):
    tab = {"name": "Corona Bitmap", "v_class": "CoronaBitmap"}
    link = {"name": map_name, "class": "CoronaBitmap"}
    return [(tab, {"name": "wAngle"}, link, "CoronaBitmap"), (tab, {"name": "filename"}, link, "CoronaBitmap")]


class ChooseOtherMap(unittest.TestCase):
    def test_another_map_of_the_same_class_builds_the_rows_again(self):
        old = model.rows_signature(corona_bitmap_rows("HDRI 091"))
        new = model.rows_signature(corona_bitmap_rows("HDRI 106"))
        self.assertNotEqual(old, new)
        self.assertEqual(old, model.rows_signature(corona_bitmap_rows("HDRI 091")))

    def test_the_values_of_the_card_are_forgotten_and_the_others_kept(self):
        store = {
            "6|CoronaBitmap|wAngle": 80.0,
            "6|CoronaBitmap|filename": "C:/hdri/091.hdr",
            "1|CoronaCam|fov": 50.0,
            "3|CoronaSun|intensity": 1.0,
        }
        model.forget_values(store, 6)
        self.assertEqual(store, {"1|CoronaCam|fov": 50.0, "3|CoronaSun|intensity": 1.0})
        model.forget_values(store, 3)
        self.assertEqual(store, {"1|CoronaCam|fov": 50.0})

    def test_the_cards_use_them(self):
        self.assertIn("rows_signature", calls_in("PropRows", "fill"))
        self.assertIn("forget_values", calls_in("LightPickCard", "_chosen"))
        self.assertIn("_forget_if_other", calls_in("EnvironmentCard", "_chosen"))
        self.assertIn("_forget_if_other", calls_in("EnvironmentCard", "use"))


if __name__ == "__main__":
    unittest.main()
