# SPDX-License-Identifier: GPL-3.0-or-later
"""How the MAXScript side reaches a property, checked in 3ds Max 2026: a node's rotation.z_rotation (the V-Ray Dome's
rotation) goes through its controller, since getProperty gives a quat with nothing below; and V-Ray's object
settings of a node (VRay_Matte_Enable...) are its user properties, which getProperty and setProperty do not reach."""

import re
import unittest
from pathlib import Path

CORE = Path(__file__).absolute().parent.parent / "package" / "OpenManager" / "openmanager_core.ms"


def function(text, name):
    m = re.search(r"^fn %s\b.*?(?=^fn |^global |\Z)" % name, text, re.S | re.M)
    if m is None:
        raise AssertionError("no fn %s in openmanager_core.ms" % name)
    return m.group(0)


class PropertyPaths(unittest.TestCase):
    def setUp(self):
        self.core = CORE.read_text(encoding="utf-8-sig")

    def test_a_transform_followed_by_more_goes_through_its_controller(self):
        step = function(self.core, "oscn_step")
        self.assertIn("obj.rotation.controller", step)
        self.assertIn("oscn_step", function(self.core, "oscn_setPath"))
        self.assertIn("oscn_step", function(self.core, "oscn_getPath"))

    def test_v_ray_object_settings_are_user_properties(self):
        self.assertIn("setUserProp obj prop val", function(self.core, "oscn_set"))
        self.assertIn("getUserProp obj prop", function(self.core, "oscn_get"))


if __name__ == "__main__":
    unittest.main()
