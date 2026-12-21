# SPDX-License-Identifier: GPL-3.0-or-later
"""Property names of the Property Selector checked against 3ds Max 2026 (Corona and V-Ray 7): a wrong name is a row
that never does anything. Corona Bitmap: wAngle is the "W rotation" that turns an HDRI, uAngle moves it along U
(uAngle 30 puts uvwOffset.x at 0.083). Bitmaptexture has no gamma; the Corona renderer's sampling lock is
lockSamplingPattern. An older name ticked or stored in a setup is read under its new one."""

import unittest

from openmanager import model


def names(v_class):
    return [p["name"] for t in model.all_tabs() if t["v_class"] == v_class for p in t["props"]]


class PropertyNames(unittest.TestCase):
    def test_the_corona_bitmap_turns_with_w_and_says_what_u_does(self):
        rows = {p["name"]: p for t in model.all_tabs() if t["v_class"] == "CoronaBitmap" for p in t["props"]}
        self.assertEqual(rows["wAngle"]["short"], "W rotation")
        self.assertNotIn("Rotation", rows["uAngle"]["short"])
        self.assertIn("CoronaBitmap|wAngle", model.default_enabled(6))
        self.assertNotIn("CoronaBitmap|uAngle", model.default_enabled(6))

    def test_names_3ds_max_does_not_have_are_not_offered(self):
        self.assertNotIn("gamma", names("Bitmaptexture"))
        self.assertNotIn("lockSampling", names("CoronaRenderer"))
        self.assertIn("lockSamplingPattern", names("CoronaRenderer"))

    def test_an_old_name_ticked_or_stored_is_read_under_its_new_one(self):
        self.assertEqual(
            model.renamed_keys(["CoronaRenderer|lockSampling", "CoronaRenderer|lockSamplingPattern", "X|y"]),
            ["CoronaRenderer|lockSamplingPattern", "X|y"],
        )
        s = model.empty_setup(1)
        s["props"] = {"25|CoronaRenderer|lockSampling": True, "1|CoronaCam|fov": 40.0}
        s = model.normalize(s)
        self.assertEqual(s["props"], {"25|CoronaRenderer|lockSamplingPattern": True, "1|CoronaCam|fov": 40.0})


if __name__ == "__main__":
    unittest.main()
