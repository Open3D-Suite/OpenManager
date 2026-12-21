# SPDX-License-Identifier: GPL-3.0-or-later
"""The Environment list offers HDRIs (.hdr and .exr), colour corrections with one below them and the sky of the
engine; nothing else, except a map a setup already uses."""

import unittest

from test_security import load_maxlink


def bitmap(name, path, cls="CoronaBitmap"):
    m = {"name": name, "class": cls, "path": path}
    m["chain"] = [dict(m)]
    return m


def above(cls, name, *below):
    m = {"name": name, "class": cls, "path": ""}
    m["chain"] = [{"name": name, "class": cls, "path": ""}] + [link for b in below for link in b["chain"]]
    return m


class EnvironmentList(unittest.TestCase):
    def setUp(self):
        maxlink = load_maxlink()
        hdr = bitmap("Sky HDR", "C:/hdri/sky.hdr")
        exr = bitmap("Sky EXR", "C:/hdri/sky.EXR")
        jpg = bitmap("Wood", "C:/maps/wood.jpg")
        self.maps = [
            hdr,
            exr,
            jpg,
            above("CoronaColorCorrect", "CC HDR", hdr),
            above("CoronaColorCorrect", "CC wood", jpg),
            above("CoronaSelect", "Select", hdr),
            {"name": "Corona Sky", "class": "CoronaSky", "path": "", "chain": []},
            {"name": "V-Ray Sky", "class": "VRaySky", "path": "", "chain": []},
            {"name": "Max Sky", "class": "Physical_Sun___Sky_Environment", "path": "", "chain": []},
            {"name": "Gradient", "class": "Gradient", "path": "", "chain": [], "offer": True},
        ]
        self.scene = lambda engine: maxlink.Scene({"maps": self.maps, "engine": engine})

    def names(self, engine, keep=None):
        return [m["name"] for m in self.scene(engine).offered_maps(keep)]

    def test_corona_offers_its_hdris_their_colour_corrections_and_its_sky(self):
        self.assertEqual(self.names("Corona"), ["Sky HDR", "Sky EXR", "CC HDR", "Corona Sky"])

    def test_the_sky_is_the_one_of_the_engine(self):
        self.assertIn("V-Ray Sky", self.names("V-Ray 7"))
        self.assertNotIn("Corona Sky", self.names("V-Ray 7"))

    def test_an_engine_without_a_sky_of_its_own_offers_the_sky_of_3ds_max(self):
        self.assertEqual(self.names("Arnold"), ["Sky HDR", "Sky EXR", "CC HDR", "Max Sky"])

    def test_a_map_a_setup_uses_stays_in_the_list(self):
        self.assertIn("Gradient", self.names("Corona", keep=[("Gradient", "Gradient")]))


if __name__ == "__main__":
    unittest.main()
