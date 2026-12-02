# SPDX-License-Identifier: GPL-3.0-or-later
"""Where the window points a setup at another camera, sun or dome, it goes through model.point_at, which drops the
old node's lasting ID: setting the handle alone kept the ID of the camera before, and the next scene read took the
setup and the viewport back to it."""

import ast
import unittest
from pathlib import Path

PACKAGE = Path(__file__).absolute().parent.parent / "package" / "OpenManager" / "openmanager"

# (file, class, method): the places that point a setup at a node the person chose
CHOOSERS = [
    ("cards.py", "CameraCard", "_chosen"),
    ("cards.py", "LightPickCard", "_chosen"),
    ("window.py", "SceneManager", "_camera_sync_tick"),
]


def method(file, class_name, name):
    tree = ast.parse((PACKAGE / file).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for f in node.body:
                if isinstance(f, ast.FunctionDef) and f.name == name:
                    return f
    raise AssertionError("no %s.%s in %s" % (class_name, name, file))


def calls_point_at(func):
    return any(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "point_at"
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "model"
        for n in ast.walk(func)
    )


def sets_a_handle(func):
    """x["handle"] = ... or x.update(handle=...): a handle set without point_at."""
    for n in ast.walk(func):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "handle":
                    return True
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "update":
            if any(k.arg == "handle" for k in n.keywords):
                return True
    return False


class ChoosingANode(unittest.TestCase):
    def test_every_chooser_goes_through_point_at(self):
        for file, class_name, name in CHOOSERS:
            with self.subTest("%s.%s" % (class_name, name)):
                func = method(file, class_name, name)
                self.assertTrue(calls_point_at(func), "it does not call model.point_at")
                self.assertFalse(sets_a_handle(func), "it sets the handle itself, keeping the old node's ID")


if __name__ == "__main__":
    unittest.main()
