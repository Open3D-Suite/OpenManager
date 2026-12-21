# SPDX-License-Identifier: GPL-3.0-or-later
"""A Sun or Dome card switched off in a setup switches off every light of its kind, when the card is in use (shown in
the window for this engine); a card nobody shows leaves the lights as they are."""

import unittest

from test_security import load_maxlink


class LightsOff(unittest.TestCase):
    def setUp(self):
        self.maxlink = load_maxlink()
        from openmanager import model

        self.model = model
        self.scene = self.maxlink.Scene(
            {
                "lights": [
                    {"handle": 10, "name": "Sun A", "class": "CoronaSun", "kind": "sun"},
                    {"handle": 11, "name": "Sun B", "class": "CoronaSun", "kind": "sun"},
                    {"handle": 20, "name": "Dome", "class": "VRayLight", "kind": "dome"},
                ]
            }
        )

    def lights(self, s, shown):
        opts = {} if shown is None else {"cards_shown": shown}
        acts = self.maxlink.actions(s, self.scene, lambda card: [], None, False, opts)
        return [a for a in acts if a[0] in ("sun", "dome")]

    def test_a_sun_card_off_switches_every_sun_off(self):
        s = self.model.empty_setup(1)
        self.assertFalse(s["sun"]["enabled"])
        self.assertEqual(self.lights(s, [3]), [("sun", (), (10, 11))])

    def test_a_dome_card_off_switches_every_dome_off(self):
        s = self.model.empty_setup(1)
        self.assertEqual(self.lights(s, [4]), [("dome", (), (20,))])

    def test_a_card_that_is_not_shown_leaves_the_lights_alone(self):
        s = self.model.empty_setup(1)
        self.assertEqual(self.lights(s, [1, 6]), [])
        self.assertEqual(self.lights(s, None), [])

    def test_a_sun_card_on_keeps_its_sun(self):
        s = self.model.empty_setup(1)
        s["sun"].update(enabled=True, handle=11, name="Sun B")
        self.assertEqual(self.lights(s, [3]), [("sun", (11,), (10, 11))])


if __name__ == "__main__":
    unittest.main()
