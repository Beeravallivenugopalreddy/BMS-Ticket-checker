import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main
from main import ShowInfo, CatInfo, filter_shows, detect_changes, build_state


def show(tc, date="20260101", venue="PVR X", sid="1", status="3"):
    return ShowInfo("V", venue, sid, date, "t", tc, "", [CatInfo("Gold", "100", status)])


class Tests(unittest.TestCase):
    def test_time_periods(self):
        shows = [show("0500"), show("0030"), show("2100"), show("1000")]
        night = filter_shows(shows, "", "night", "")
        self.assertEqual({s.time_code for s in night}, {"0030", "2100"})
        morning = filter_shows(shows, "", "morning", "")
        self.assertEqual({s.time_code for s in morning}, {"0500", "1000"})

    def test_bad_time_code_excluded(self):
        self.assertEqual(filter_shows([show("")], "", "night", ""), [])

    def test_sold_out_back(self):
        old = build_state([show("1900", status="0")], [])
        new = build_state([show("1900", status="3")], [])
        self.assertTrue(any("BACK" in c for c in detect_changes(old, new)))

    def test_new_show(self):
        old = build_state([show("1900")], [])
        new = build_state([show("1900"), show("2200", sid="2")], [])
        self.assertEqual(len(detect_changes(old, new)), 1)

    def test_format_filter(self):
        a = show("1900"); a.screen_attr = "3D"
        b = show("1900", venue="Prasads: PCX HDR by Barco")
        c = show("1900")
        got = filter_shows([a, b, c], "", "", "", "3d, hdr by barco")
        self.assertEqual(got, [a, b])

    def test_state_key_has_event(self):
        a = show("1900"); a.event_code = "ET1"
        b = show("1900"); b.event_code = "ET2"
        self.assertEqual(len(build_state([a, b], [])["shows"]), 2)

    def test_url_env_fallback(self):
        self.assertTrue(main.CONFIG["url"])


if __name__ == "__main__":
    unittest.main()
