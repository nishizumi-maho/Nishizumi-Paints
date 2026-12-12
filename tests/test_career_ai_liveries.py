import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "Nishizumi_Paintsv6_nobrowser.py"
SPEC = importlib.util.spec_from_file_location("nishizumi_paints_career_ai_test_module", MODULE_PATH)
APP = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = APP
SPEC.loader.exec_module(APP)


CAR = "mx5 mx52016"


def _driver(car_idx, user_id, name, number, is_ai=True):
    return {
        "CarIdx": car_idx,
        "UserID": user_id,
        "UserName": name,
        "CarNumber": str(number),
        "CarPath": CAR,
        "CarID": 67,
        "CarIsAI": 1 if is_ai else 0,
        "TeamID": 0,
        "CarScreenName": "Global Mazda MX-5 Cup",
    }


def _career_session(session_id=0, roster_name="Career Roster", jay_id=9701):
    # The shape iRacing's Career Mode reported in a live MX-5 career session.
    weekend = {"SessionID": session_id, "SubSessionID": 0, "AIRosterName": roster_name, "AIRosterID": None, "TrackName": "virginia 2022 south"}
    driver_info = {
        "DriverCarIdx": 0,
        "DriverUserID": 697744,
        "Drivers": [
            _driver(0, 697744, "Local Driver", 36, is_ai=False),
            _driver(1, 9700, "Steve Myers", 14),
            _driver(2, jay_id, "Jay Scullin", 53),
        ],
    }
    return APP._build_session_from_parts(weekend, driver_info)


def _user(session, name):
    return next(user for user in session.users if user.display_name == name)


class _TmpDirs(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        self.tmp = tmp
        self.paints = tmp / "paint"
        self.overrides_path = tmp / "overrides.json"
        self.cache_root = tmp / "cache"
        originals = {
            "default_driver_paint_overrides_path": lambda: self.overrides_path,
            "default_driver_paint_override_cache_dir": lambda: self.cache_root,
            "remember_previous_paint_file": lambda *a, **k: False,
        }
        for name, value in originals.items():
            original = getattr(APP, name)
            setattr(APP, name, value)
            self.addCleanup(setattr, APP, name, original)

    def make_tga(self, name="custom.tga", payload=b"x" * 64):
        path = self.tmp / name
        path.write_bytes(payload)
        return path


class CareerDetectionTests(unittest.TestCase):
    def test_career_roster_is_detected_and_ai_drivers_get_a_name_scope(self):
        session = _career_session()
        self.assertTrue(APP.session_is_career_mode(session))
        self.assertEqual(_user(session, "Jay Scullin").override_scope, "career:jay scullin")
        self.assertEqual(_user(session, "Local Driver").override_scope, "")

    def test_ordinary_ai_races_are_not_career_mode(self):
        for roster_name in ("", "2026 ARCA AI - 317813"):
            session = _career_session(roster_name=roster_name)
            self.assertFalse(APP.session_is_career_mode(session), roster_name)
            self.assertEqual(_user(session, "Jay Scullin").override_scope, "")

    def test_a_roster_with_an_id_is_not_the_career_roster(self):
        self.assertFalse(APP.is_career_ai_roster("Career Roster", "12345"))
        self.assertTrue(APP.is_career_ai_roster("  career   ROSTER ", ""))

    def test_scope_is_not_part_of_session_equality(self):
        session = _career_session()
        jay = _user(session, "Jay Scullin")
        self.assertEqual(jay, replace(jay, override_scope=""))


class CareerOverrideKeyTests(unittest.TestCase):
    def test_career_keys_follow_the_driver_name_not_the_id(self):
        a = APP._driver_paint_override_key(9701, "car", CAR, "career:jay scullin")
        b = APP._driver_paint_override_key(9700, "car", CAR, "career:Jay  Scullin")
        self.assertEqual(a, b)
        self.assertNotEqual(a, APP._driver_paint_override_key(9701, "car", CAR))

    def test_unscoped_entries_keep_their_old_shape(self):
        entry = APP._normalize_driver_paint_override_entry({"user_id": 9701, "kind": "car", "directory": CAR, "scheme_id": "1"})
        self.assertNotIn("scope", entry)
        self.assertEqual(APP._driver_paint_override_key_for_entry(entry), APP._driver_paint_override_key(9701, "car", CAR))
        self.assertTrue(APP._driver_paint_override_key_for_entry(entry).startswith("car:9701:"))

    def test_unknown_scopes_are_dropped(self):
        self.assertEqual(APP.normalize_driver_paint_override_scope("team:1"), "")


class CareerFixedPaintTests(_TmpDirs):
    def test_assigned_file_comes_back_in_the_next_race_of_the_season(self):
        session = _career_session(session_id=0)
        jay = _user(session, "Jay Scullin")
        saved, logs, entry = APP.assign_driver_paint_override_from_local_file(
            session=session, user=jay, kind="car", source_path=self.make_tga(), paints_dir=self.paints
        )
        self.assertTrue(saved, logs)
        self.assertEqual(entry["scope"], "career:jay scullin")
        target = self.paints / CAR / "car_9701.tga"
        target.unlink()

        next_race = _career_session(session_id=1)
        applied, _logs = APP.apply_driver_paint_overrides(session=next_race, saved=[], paints_dir=self.paints)
        self.assertEqual([item.file_path for item in applied], [target])
        self.assertEqual(target.read_bytes(), b"x" * 64)

    def test_the_paint_follows_the_driver_when_iracing_renumbers_the_roster(self):
        session = _career_session()
        APP.assign_driver_paint_override_from_local_file(
            session=session, user=_user(session, "Jay Scullin"), kind="car", source_path=self.make_tga(), paints_dir=self.paints
        )
        renumbered = _career_session(session_id=2, jay_id=9705)
        applied, _logs = APP.apply_driver_paint_overrides(session=renumbered, saved=[], paints_dir=self.paints)
        self.assertEqual([item.file_path.name for item in applied], ["car_9705.tga"])

    def test_career_paints_never_reach_an_ordinary_ai_race(self):
        session = _career_session()
        APP.assign_driver_paint_override_from_local_file(
            session=session, user=_user(session, "Jay Scullin"), kind="car", source_path=self.make_tga(), paints_dir=self.paints
        )
        ordinary = _career_session(session_id=3, roster_name="")
        applied, _logs = APP.apply_driver_paint_overrides(session=ordinary, saved=[], paints_dir=self.paints)
        self.assertEqual(applied, [])

    def test_forget_removes_only_the_career_paint(self):
        session = _career_session()
        jay = _user(session, "Jay Scullin")
        APP.assign_driver_paint_override_from_local_file(session=session, user=jay, kind="car", source_path=self.make_tga(), paints_dir=self.paints)
        removed, _files, _bytes = APP.forget_driver_paint_override(jay.user_id, "car", jay.directory, scope=jay.override_scope)
        self.assertTrue(removed)
        self.assertEqual(APP.load_driver_paint_overrides(), {})

    def test_a_non_tga_file_is_refused(self):
        session = _career_session()
        saved, logs, entry = APP.assign_driver_paint_override_from_local_file(
            session=session, user=_user(session, "Jay Scullin"), kind="car", source_path=self.make_tga("paint.png"), paints_dir=self.paints
        )
        self.assertEqual((saved, entry), ([], None))
        self.assertIn("not a .tga", logs[0])

    def test_a_spec_map_next_to_the_picked_paint_is_used(self):
        session = _career_session()
        source = self.make_tga("car_mine.tga")
        (self.tmp / "car_spec_mine.mip").write_bytes(b"spec")
        saved, _logs, _entry = APP.assign_driver_paint_override_from_local_file(
            session=session, user=_user(session, "Jay Scullin"), kind="car", source_path=source, paints_dir=self.paints
        )
        self.assertIn("car_spec_9701.mip", {item.file_path.name for item in saved})

    def test_helmet_from_file_is_kept_for_the_driver(self):
        session = _career_session()
        saved, _logs, entry = APP.assign_driver_paint_override_from_local_file(
            session=session, user=_user(session, "Steve Myers"), kind="helmet", source_path=self.make_tga("helmet.tga"), paints_dir=self.paints
        )
        self.assertEqual([item.file_path.name for item in saved], ["helmet_9700.tga"])
        self.assertEqual(entry["scope"], "career:steve myers")


class CareerRandomKeepTests(_TmpDirs):
    def _random_car(self, session, name, payload):
        user = _user(session, name)
        car_dir = self.paints / CAR
        car_dir.mkdir(parents=True, exist_ok=True)
        path = car_dir / f"car_{user.user_id}.tga"
        path.write_bytes(payload)
        download_id = APP.DownloadId(user_id=user.user_id, directory=CAR, paint_type=APP.PaintType.CAR, tp_scheme_id=f"pool-{name}", tp_source="fallback_local")
        return APP.SavedFile(session_id=session.session_id, download_id=download_id, file_path=path)

    def test_first_random_paint_is_kept_and_reused_next_race(self):
        session = _career_session()
        fallback = [self._random_car(session, "Jay Scullin", b"first random")]
        logs = APP.remember_career_ai_random_liveries(session, fallback)
        self.assertIn("kept 1", logs[0])

        later = [self._random_car(session, "Jay Scullin", b"second random")]
        self.assertEqual(APP.remember_career_ai_random_liveries(session, later), [])
        stored = json.loads(self.overrides_path.read_text(encoding="utf-8"))["overrides"]
        (entry,) = stored.values()
        self.assertEqual((entry["source"], entry["scope"]), ("career_random", "career:jay scullin"))

        (self.paints / CAR / "car_9701.tga").unlink()
        applied, _logs = APP.apply_driver_paint_overrides(session=_career_session(session_id=5), saved=[], paints_dir=self.paints)
        self.assertEqual(applied[0].file_path.read_bytes(), b"first random")

    def test_ordinary_ai_random_paints_are_not_kept(self):
        session = _career_session(roster_name="")
        fallback = [self._random_car(session, "Jay Scullin", b"random")]
        self.assertEqual(APP.remember_career_ai_random_liveries(session, fallback), [])
        self.assertFalse(self.overrides_path.exists())


class CareerSettingsTests(unittest.TestCase):
    def test_career_settings_default_on_and_round_trip(self):
        config = APP.AppConfig()
        self.assertTrue(config.random_fallback_career_ai)
        self.assertTrue(config.career_ai_keep_random_liveries)


if __name__ == "__main__":
    unittest.main()
