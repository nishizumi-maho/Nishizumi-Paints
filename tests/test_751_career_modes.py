import importlib.util
import json
import logging
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "Nishizumi_Paintsv6_nobrowser.py"
SPEC = importlib.util.spec_from_file_location("nishizumi_paints_751_career_modes_test_module", MODULE_PATH)
APP = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = APP
SPEC.loader.exec_module(APP)


CAR = "mx5 mx52016"
CAREER_LIST = "https://www.tradingpaints.com/collections/view/999"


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


def _session(roster_name="Career Roster", session_id=0):
    weekend = {"SessionID": session_id, "SubSessionID": 0, "AIRosterName": roster_name, "AIRosterID": None, "TrackName": "virginia 2022 south"}
    driver_info = {
        "DriverCarIdx": 0,
        "DriverUserID": 697744,
        "Drivers": [
            _driver(0, 697744, "Local Driver", 36, is_ai=False),
            _driver(1, 9700, "Steve Myers", 14),
            _driver(2, 9701, "Jay Scullin", 53),
            _driver(3, 12345, "Real Racer", 7, is_ai=False),
        ],
    }
    return APP._build_session_from_parts(weekend, driver_info)


def _user(session, name):
    return next(user for user in session.users if user.display_name == name)


class CareerPaintSourceHelperTests(unittest.TestCase):
    def test_sources_and_normalize(self):
        self.assertEqual(APP.CAREER_AI_PAINT_SOURCES, ("off", "random", "collections", "collections_then_random"))
        for value in APP.CAREER_AI_PAINT_SOURCES:
            self.assertEqual(APP.normalize_career_ai_paint_source(value), value)
        self.assertEqual(APP.normalize_career_ai_paint_source(" Collections-Then-Random "), "collections_then_random")
        self.assertEqual(APP.normalize_career_ai_paint_source("nonsense"), "random")
        self.assertEqual(APP.normalize_career_ai_paint_source(None, default="off"), "off")
        self.assertEqual(APP.normalize_career_ai_paint_source("", default="bad"), "random")

    def test_legacy_mapping(self):
        self.assertEqual(APP.career_ai_paint_source_from_legacy(False, ["999"]), "off")
        self.assertEqual(APP.career_ai_paint_source_from_legacy(False, []), "off")
        self.assertEqual(APP.career_ai_paint_source_from_legacy(True, ["999"]), "collections_then_random")
        self.assertEqual(APP.career_ai_paint_source_from_legacy(True, []), "random")
        self.assertEqual(APP.career_ai_paint_source_from_legacy(True, CAREER_LIST), "collections_then_random")
        self.assertEqual(APP.career_ai_paint_source_from_legacy(True, "   "), "random")

    def test_general_pool_modes_round_trip(self):
        self.assertEqual(APP.TP_COLLECTION_POOL_MODES, ("collections_then_random", "collections_only_repeat", "collections_only"))
        for mode in APP.TP_COLLECTION_POOL_MODES:
            self.assertEqual(APP.tp_collection_pool_mode_from_flags(*APP.tp_collection_pool_flags_for_mode(mode)), mode)
        self.assertEqual(APP.tp_collection_pool_flags_for_mode("collections_then_random"), (True, False))
        self.assertEqual(APP.tp_collection_pool_flags_for_mode("collections_only_repeat"), (False, True))
        self.assertEqual(APP.tp_collection_pool_flags_for_mode("collections_only"), (False, False))
        # Showroom coverage never repeats, so (True, True) is the first mode.
        self.assertEqual(APP.tp_collection_pool_mode_from_flags(True, True), "collections_then_random")
        self.assertEqual(APP.tp_collection_pool_flags_for_mode("unknown"), (True, False))


class CareerConfigMigrationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = APP.ConfigStore()
        self.store.path = Path(tmp.name) / "settings.json"

    def _load(self, raw):
        self.store.path.write_text(json.dumps(raw), encoding="utf-8")
        return self.store.load()

    def _saved_raw(self, config):
        self.store.save(config)
        return json.loads(self.store.path.read_text(encoding="utf-8"))

    def test_migration_matrix(self):
        cases = [
            # (raw random switch or missing, career list, repeat) -> mode
            ({"random_fallback_career_ai": False, "career_ai_collection_sources": "999"}, "off"),
            ({"random_fallback_career_ai": False}, "off"),
            ({"random_fallback_career_ai": True, "career_ai_collection_sources": CAREER_LIST}, "collections_then_random"),
            ({"random_fallback_career_ai": True}, "random"),
            ({"career_ai_collection_sources": "999"}, "collections_then_random"),
            ({}, "random"),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                config = self._load({"retries": 3, **raw})
                self.assertEqual(config.career_ai_paint_source, expected)
                self.assertEqual(config.random_fallback_career_ai, expected != "off")

    def test_migration_keeps_repeat_and_copies_the_ai_accessory_switches(self):
        config = self._load({
            "random_fallback_career_ai": True,
            "career_ai_collection_sources": "999",
            "career_ai_collection_repeat": False,
            "random_accessory_defaults_migrated": True,
            "random_helmets_ai": False,
            "random_suits_ai": True,
        })
        self.assertEqual(config.career_ai_paint_source, "collections_then_random")
        self.assertFalse(config.career_ai_collection_repeat)
        self.assertFalse(config.career_ai_helmets)
        self.assertTrue(config.career_ai_suits)

    def test_saved_values_win_over_the_old_switch(self):
        config = self._load({
            "random_fallback_career_ai": True,
            "career_ai_paint_source": "collections",
            "career_ai_helmets": False,
            "career_ai_suits": False,
            "random_accessory_defaults_migrated": True,
            "random_helmets_ai": True,
        })
        self.assertEqual(config.career_ai_paint_source, "collections")
        self.assertFalse(config.career_ai_helmets)
        self.assertFalse(config.career_ai_suits)
        self.assertEqual(self._load({"career_ai_paint_source": "bogus"}).career_ai_paint_source, "random")

    def test_save_is_downgrade_safe(self):
        for mode, expected_switch in (("off", False), ("random", True), ("collections", True), ("collections_then_random", True)):
            with self.subTest(mode=mode):
                config = APP.AppConfig()
                config.career_ai_paint_source = mode
                config.random_fallback_career_ai = not expected_switch
                raw = self._saved_raw(config)
                self.assertEqual(raw["career_ai_paint_source"], mode)
                self.assertIs(raw["random_fallback_career_ai"], expected_switch)
                self.assertIn("career_ai_helmets", raw)
                self.assertIn("career_ai_suits", raw)
                reloaded = self.store.load()
                self.assertEqual(reloaded.career_ai_paint_source, mode)

    def test_a_7_5_0_file_round_trips_to_the_same_behaviour(self):
        config = self._load({"random_fallback_career_ai": True, "career_ai_collection_sources": "999", "career_ai_collection_repeat": True})
        raw = self._saved_raw(config)
        self.assertEqual(raw["career_ai_paint_source"], "collections_then_random")
        self.assertTrue(raw["random_fallback_career_ai"])
        self.assertTrue(raw["career_ai_collection_repeat"])

    def test_the_migration_is_logged_once(self):
        with mock.patch.object(APP, "_CAREER_AI_PAINT_SOURCE_MIGRATION_LOGGED", False):
            with self.assertLogs(level="INFO") as captured:
                self._load({"random_fallback_career_ai": True, "career_ai_collection_sources": "999"})
                self._load({"random_fallback_career_ai": True, "career_ai_collection_sources": "999"})
                logging.info("end")
        migration_lines = [line for line in captured.output if "Career Mode AI settings updated" in line]
        self.assertEqual(len(migration_lines), 1)
        self.assertIn("career collections first, random paints fill the rest", migration_lines[0])

    def test_a_general_list_alone_is_copied_to_career_collections(self):
        general = "https://www.tradingpaints.com/collections/view/555 777"
        expected_list = APP.normalize_tp_collection_pool_sources_text(general)
        cases = [
            # (allow_showroom, repeat_when_strict) -> (mode, career repeat)
            ((True, False), ("collections_then_random", False)),
            ((True, True), ("collections_then_random", False)),
            ((False, False), ("collections", False)),
            ((False, True), ("collections", True)),
        ]
        for (allow, repeat), (mode, career_repeat) in cases:
            with self.subTest(allow=allow, repeat=repeat):
                config = self._load({
                    "random_fallback_career_ai": True,
                    "career_ai_collection_repeat": True,
                    "tp_fallback_mode": "online",
                    "tp_collection_pool_sources": general,
                    "tp_collection_pool_allow_showroom_fallback": allow,
                    "tp_collection_pool_repeat_when_strict": repeat,
                })
                self.assertEqual(config.career_ai_collection_sources, expected_list)
                self.assertEqual(APP.parse_tp_collection_ids_from_text(config.career_ai_collection_sources), ["555", "777"])
                self.assertEqual(config.career_ai_paint_source, mode)
                self.assertIs(config.career_ai_collection_repeat, career_repeat)
                self.assertTrue(config.random_fallback_career_ai)
                # The general list and its switches are untouched.
                self.assertEqual(config.tp_collection_pool_sources, expected_list)
                self.assertIs(config.tp_collection_pool_allow_showroom_fallback, allow)
                self.assertIs(config.tp_collection_pool_repeat_when_strict, bool(repeat and not allow))
                raw = self._saved_raw(config)
                self.assertEqual(raw["career_ai_collection_sources"], expected_list)
                self.assertEqual(raw["tp_collection_pool_sources"], expected_list)

    def test_the_general_list_is_copied_with_the_default_random_switch(self):
        config = self._load({"tp_collection_pool_sources": "555"})
        self.assertEqual(APP.parse_tp_collection_ids_from_text(config.career_ai_collection_sources), ["555"])
        self.assertEqual(config.career_ai_paint_source, "collections_then_random")

    def test_no_copy_cases(self):
        cases = [
            ("local mode", {"random_fallback_career_ai": True, "tp_fallback_mode": "local", "tp_collection_pool_sources": "555"}, "random", ""),
            (
                "career list already set",
                {"random_fallback_career_ai": True, "tp_fallback_mode": "online", "tp_collection_pool_sources": "555", "career_ai_collection_sources": "999"},
                "collections_then_random",
                "999",
            ),
            ("random off", {"random_fallback_career_ai": False, "tp_fallback_mode": "online", "tp_collection_pool_sources": "555"}, "off", ""),
            ("no general list", {"random_fallback_career_ai": True, "tp_fallback_mode": "online"}, "random", ""),
            (
                "already migrated",
                {
                    "random_fallback_career_ai": True,
                    "tp_fallback_mode": "online",
                    "tp_collection_pool_sources": "555",
                    "tp_collection_pool_allow_showroom_fallback": False,
                    "career_ai_paint_source": "random",
                    "career_ai_collection_repeat": True,
                },
                "random",
                "",
            ),
        ]
        for name, raw, mode, career_ids in cases:
            with self.subTest(name):
                config = self._load(raw)
                self.assertEqual(config.career_ai_paint_source, mode)
                self.assertEqual(" ".join(APP.parse_tp_collection_ids_from_text(config.career_ai_collection_sources)), career_ids)
                self.assertEqual(APP.parse_tp_collection_ids_from_text(config.tp_collection_pool_sources), ["555"] if "555" in json.dumps(raw) else [])
        already = self._load(cases[-1][1])
        self.assertTrue(already.career_ai_collection_repeat)

    def test_the_copy_is_in_the_migration_log(self):
        with mock.patch.object(APP, "_CAREER_AI_PAINT_SOURCE_MIGRATION_LOGGED", False):
            with self.assertLogs(level="INFO") as captured:
                self._load({"tp_fallback_mode": "online", "tp_collection_pool_sources": "555"})
        (line,) = [line for line in captured.output if "Career Mode AI settings updated" in line]
        self.assertIn("copied to Career collections", line)
        self.assertIn("(555)", line)
        self.assertIn("career collections first, random paints fill the rest", line)

    def test_defaults(self):
        config = APP.AppConfig()
        self.assertEqual(config.career_ai_paint_source, "random")
        self.assertTrue(config.career_ai_helmets)
        self.assertTrue(config.career_ai_suits)


class CollectionSummaryTests(unittest.TestCase):
    def setUp(self):
        mapping = ("mx5 mx52016", {"mid": 67, "tp_name": "Global Mazda MX-5 Cup"})
        for patcher in (
            mock.patch.object(APP, "_tp_showroom_mapping_entry_for_directory", lambda directory, mapping_path=None: mapping if directory == CAR else None),
            mock.patch.object(APP, "_tp_showroom_mapping_entry_for_mid", lambda mid, mapping_path=None, car=None: None),
            mock.patch.object(APP, "fetch_tp_collection_pool", self._fake_pool),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    @staticmethod
    def _item(scheme_id, mid, **extra):
        item = {
            "id": str(scheme_id),
            "car_make": str(mid),
            "type": "paint",
            "_nishizumi_collection_id": "358745",
            "_nishizumi_collection_title": "2026 WHELEN Mazda MX5 Cup",
        }
        if mid == 67:
            item["car_make_name"] = "Global Mazda MX-5 Cup"
        item.update(extra)
        return item

    def _fake_pool(self, collection_ids, retries, retry_backoff_seconds, cancel_event=None):
        pool = {}
        for collection_id in collection_ids:
            if collection_id == "358745":
                items = [self._item(1000 + index, 67) for index in range(2)]
                items += [self._item(2000 + index, 67, pro_user="1") for index in range(39)]
                pool[collection_id] = items
            elif collection_id == "777":
                pool[collection_id] = [
                    self._item(3000, 67, hasnumber="1", _nishizumi_collection_id="777", _nishizumi_collection_title=""),
                    self._item(3001, 118, _nishizumi_collection_id="777", _nishizumi_collection_title=""),
                    self._item(3002, 119, pro="1", _nishizumi_collection_id="777", _nishizumi_collection_title=""),
                    self._item(3003, 42, car_make_name="Ford Mustang", _nishizumi_collection_id="777", _nishizumi_collection_title=""),
                ]
            else:
                pool[collection_id] = []
        return pool

    def test_summary_counts(self):
        (summary,) = APP.summarize_tp_collections(["358745"])
        self.assertEqual((summary["collection_id"], summary["title"], summary["total"]), ("358745", "2026 WHELEN Mazda MX5 Cup", 41))
        self.assertEqual((summary["cars"], summary["helmets"], summary["suits"]), (41, 0, 0))
        (model,) = summary["car_models"]
        self.assertEqual((model["name"], model["usable"], model["pro"], model["numbered"]), ("Global Mazda MX-5 Cup", 2, 39, 0))

    def test_format_for_one_car(self):
        summaries = APP.summarize_tp_collections("https://www.tradingpaints.com/collections/view/358745")
        self.assertEqual(
            APP.format_tp_collection_summary(summaries, car_directory=CAR),
            "358745 (2026 WHELEN Mazda MX5 Cup): 41 car paints for Global Mazda MX-5 Cup: 2 usable, 39 PRO "
            "(PRO paints can't be downloaded). No helmets or suits.",
        )

    def test_format_without_a_car(self):
        text = APP.format_tp_collection_summary(APP.summarize_tp_collections(["358745"]))
        self.assertEqual(
            text,
            "358745 (2026 WHELEN Mazda MX5 Cup): 41 car paints: Global Mazda MX-5 Cup 41 (2 usable, 39 PRO). "
            "PRO paints can't be downloaded. No helmets or suits.",
        )

    def test_mixed_collection_and_empty_collection(self):
        summaries = APP.summarize_tp_collections(["777", "555"], car_directory=CAR)
        mixed, empty = summaries
        self.assertEqual((mixed["cars"], mixed["helmets"], mixed["suits"]), (2, 1, 1))
        self.assertEqual(mixed["for_car"]["numbered"], 1)
        self.assertEqual(mixed["by_kind"]["suit"]["pro"], 1)
        lines = APP.format_tp_collection_summary(summaries, car_directory=CAR).splitlines()
        self.assertEqual(
            lines[0],
            "777: 1 car paint for Global Mazda MX-5 Cup: 0 usable, 1 numbered (numbered paints aren't used); "
            "1 car paint for other cars. 1 helmet (1 usable), 1 suit (0 usable).",
        )
        self.assertIn("555: no paints found", lines[1])
        self.assertEqual(empty["total"], 0)

    def test_a_car_missing_from_the_collection(self):
        lines = APP.format_tp_collection_summary(APP.summarize_tp_collections(["777"]), car_directory=CAR)
        self.assertIn("Global Mazda MX-5 Cup", lines)
        with mock.patch.object(APP, "_tp_showroom_mapping_entry_for_directory", lambda directory, mapping_path=None: ("dallarair18", {"mid": 555, "tp_name": "Dallara IR18"})):
            text = APP.format_tp_collection_summary(APP.summarize_tp_collections(["777"]), car_directory="dallarair18")
        self.assertTrue(text.startswith("777: no car paints for Dallara IR18; 2 car paints for other cars."), text)


class _FakePassesMixin:
    """process_session on a Career Mode session, with every paint source faked."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="nishizumi-751-career-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.paints = self.root / "paint"
        self.calls = {"collection": [], "local": [], "showroom": []}
        for patcher in (
            mock.patch.dict(os.environ, {"APPDATA": str(self.root / "appdata")}),
            mock.patch.object(APP, "_collect_wanted_downloads", lambda **_kwargs: []),
            mock.patch.object(APP, "apply_tp_collection_pool_fallbacks", self._fake_collection),
            mock.patch.object(APP, "apply_local_tp_random_fallbacks", self._fake_local),
            mock.patch.object(APP, "apply_tp_showroom_fallbacks", self._fake_showroom),
            mock.patch.object(APP, "remember_previous_paint_file", lambda *a, **k: False),
            mock.patch.object(APP, "schedule_car_thumbnails", lambda *a, **k: None),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _paint(self, session, user, kind, tag, source):
        folder = self.paints / (CAR if kind == "car" else "")
        folder.mkdir(parents=True, exist_ok=True)
        paint_type = {"car": APP.PaintType.CAR, "helmet": APP.PaintType.HELMET, "suit": APP.PaintType.SUIT}[kind]
        path = folder / f"{kind}_{user.user_id}.tga"
        path.write_bytes(tag.encode() * 32)
        download_id = APP.DownloadId(
            user_id=user.user_id,
            directory=CAR,
            paint_type=paint_type,
            tp_scheme_id=f"{tag}-{kind}-{user.user_id}",
            tp_source=source,
        )
        return APP.SavedFile(session_id=session.session_id, download_id=download_id, file_path=path)

    def _fake_collection(self, session, saved, paints_dir, temp_dir, collection_ids, enable_real_drivers, enable_ai, sync_my_livery_from_server, **kwargs):
        call = {"ids": list(collection_ids), "real": enable_real_drivers, "ai": enable_ai, "kwargs": kwargs}
        self.calls["collection"].append(call)
        if list(collection_ids) != ["999"] or not enable_ai:
            return [], [], APP.RandomFallbackSummary()
        # The career collection only has a car (and helmet) for Jay Scullin. Like the
        # real pass, slots already filled (by a kept paint) are left alone.
        jay = _user(session, "Jay Scullin")
        filled = {(item.download_id.user_id, item.download_id.paint_type) for item in saved}
        items = []
        if (jay.user_id, APP.PaintType.CAR) not in filled:
            items.append(self._paint(session, jay, "car", "collection", "collection"))
        if kwargs.get("random_helmets") and kwargs.get("random_helmets_ai") and (jay.user_id, APP.PaintType.HELMET) not in filled:
            items.append(self._paint(session, jay, "helmet", "collection", "collection"))
        return items, ["collection pass"], APP.RandomFallbackSummary(attempted_targets=2, applied_targets=1, missing_source_targets=1)

    def _fill(self, session, saved, kwargs, source):
        filled = {(item.download_id.user_id, item.download_id.paint_type) for item in saved}
        items = []
        for user in session.users:
            if user.is_ai:
                car_on, helmet_on, suit_on = kwargs["enable_ai"], kwargs["random_helmets_ai"], kwargs["random_suits_ai"]
            else:
                if user.user_id == 697744:
                    continue
                car_on, helmet_on, suit_on = kwargs["enable_real_drivers"], kwargs["random_helmets_real_drivers"], kwargs["random_suits_real_drivers"]
            if car_on and (user.user_id, APP.PaintType.CAR) not in filled:
                items.append(self._paint(session, user, "car", "pool", source))
            if kwargs["random_helmets"] and helmet_on and (user.user_id, APP.PaintType.HELMET) not in filled:
                items.append(self._paint(session, user, "helmet", "pool", source))
            if kwargs["random_suits"] and suit_on and (user.user_id, APP.PaintType.SUIT) not in filled:
                items.append(self._paint(session, user, "suit", "pool", source))
        return items

    def _fake_local(self, **kwargs):
        self.calls["local"].append(kwargs)
        return self._fill(kwargs["session"], kwargs["saved"], kwargs, "random_pool"), [], APP.RandomFallbackSummary()

    def _fake_showroom(self, **kwargs):
        self.calls["showroom"].append(kwargs)
        return self._fill(kwargs["session"], kwargs["saved"], kwargs, "fallback_online"), [], APP.RandomFallbackSummary()

    def _run(self, session, **overrides):
        kwargs = dict(
            session=session,
            paints_dir=self.paints,
            temp_dir=self.root / "temp",
            ai_rosters_dir=None,
            max_concurrent_manifests=2,
            max_concurrent_downloads=2,
            download_workers_mode="manual",
            manual_manifest_workers=2,
            manual_download_workers=2,
            manual_save_workers=2,
            retries=1,
            retry_backoff_seconds=0.0,
            sync_my_livery_from_server=False,
            random_fallback_real_drivers=True,
            random_fallback_ai=True,
            random_helmets=True,
            random_suits=True,
            random_helmets_real_drivers=True,
            random_helmets_ai=True,
            random_suits_real_drivers=True,
            random_suits_ai=True,
            disable_random_in_team_events=True,
            disable_random_for_local_user=True,
            team_driver_personal_fallback_slots=(),
            ai_collection_skip_random_cars=True,
            ai_collection_skip_random_helmets=True,
            ai_collection_skip_random_suits=True,
            keep_tp_paints_in_random_pool=False,
            max_random_pool_gb=0.0,
            tp_fallback_mode="local",
            tp_collection_pool_sources="",
            tp_collection_pool_allow_showroom_fallback=True,
            tp_collection_pool_repeat_when_strict=False,
            career_ai_keep_random_liveries=False,
            career_ai_collection_sources=CAREER_LIST,
            career_ai_paint_source="collections_then_random",
            career_ai_helmets=True,
            career_ai_suits=True,
        )
        kwargs.update(overrides)
        saved, _monitor, _rows = APP.process_session(**kwargs)
        return saved

    def _career_calls(self):
        return [call for call in self.calls["collection"] if call["ids"] == ["999"]]

    def _general_calls(self):
        return [call for call in self.calls["collection"] if call["ids"] == ["555"]]

    def _random_call(self):
        calls = self.calls["local"] + self.calls["showroom"]
        self.assertEqual(len(calls), 1, calls)
        return calls[0]


class CareerModeProcessSessionTests(_FakePassesMixin, unittest.TestCase):
    def test_off_gives_career_ai_nothing(self):
        saved = self._run(_session(), career_ai_paint_source="off", career_ai_keep_random_liveries=True)
        self.assertEqual(self._career_calls(), [])
        call = self._random_call()
        self.assertFalse(call["enable_ai"])
        self.assertFalse(call["random_helmets_ai"])
        self.assertFalse(call["random_suits_ai"])
        self.assertFalse({9700, 9701} & {item.download_id.user_id for item in saved})
        self.assertEqual(APP.load_driver_paint_overrides(), {})

    def test_random_skips_the_career_collections(self):
        saved = self._run(_session(), career_ai_paint_source="random")
        self.assertEqual(self._career_calls(), [])
        call = self._random_call()
        self.assertTrue(call["enable_ai"])
        self.assertTrue(call["random_helmets_ai"])
        self.assertTrue((self.paints / CAR / "car_9701.tga").read_bytes().startswith(b"pool"))
        self.assertEqual({item.download_id.tp_source for item in saved if item.download_id.user_id in {9700, 9701}}, {"random_pool"})

    def test_collections_only_leaves_the_rest_alone(self):
        self._run(_session(), career_ai_paint_source="collections")
        (career_call,) = self._career_calls()
        self.assertTrue(career_call["ai"])
        self.assertFalse(career_call["real"])
        self.assertTrue(career_call["kwargs"]["strict_collection_only"])
        self.assertEqual(career_call["kwargs"]["leftover_note"], "they keep iRacing's default paint")
        self.assertEqual(career_call["kwargs"]["log_label"], "Career collections")
        call = self._random_call()
        self.assertFalse(call["enable_ai"])
        self.assertFalse(call["random_helmets_ai"])
        # Real drivers keep today's gating.
        self.assertTrue(call["enable_real_drivers"])
        self.assertTrue((self.paints / CAR / "car_9701.tga").read_bytes().startswith(b"collection"))
        self.assertFalse((self.paints / CAR / "car_9700.tga").exists())

    def test_collections_then_random_fills_the_rest(self):
        self._run(_session(), career_ai_paint_source="collections_then_random", career_ai_collection_repeat=False)
        (career_call,) = self._career_calls()
        self.assertEqual(career_call["kwargs"]["leftover_note"], "random paints fill the rest")
        self.assertFalse(career_call["kwargs"]["allow_repeating_when_exhausted"])
        call = self._random_call()
        self.assertTrue(call["enable_ai"])
        self.assertIn(9701, {item.download_id.user_id for item in call["saved"]})
        self.assertTrue((self.paints / CAR / "car_9701.tga").read_bytes().startswith(b"collection"))
        self.assertTrue((self.paints / CAR / "car_9700.tga").read_bytes().startswith(b"pool"))

    def test_a_collection_mode_with_an_empty_list_runs_no_collection_pass(self):
        self._run(_session(), career_ai_paint_source="collections", career_ai_collection_sources="")
        self.assertEqual(self._career_calls(), [])
        self.assertFalse(self._random_call()["enable_ai"])

    def test_collections_still_run_in_local_mode(self):
        self._run(_session(), career_ai_paint_source="collections", tp_fallback_mode="local")
        self.assertEqual(len(self._career_calls()), 1)

    def test_career_helmet_and_suit_switches(self):
        self._run(
            _session(),
            career_ai_paint_source="collections_then_random",
            career_ai_helmets=False,
            career_ai_suits=True,
            random_helmets_ai=True,
            random_suits_ai=False,
            random_helmets=True,
            random_suits=True,
        )
        (career_call,) = self._career_calls()
        self.assertFalse(career_call["kwargs"]["random_helmets_ai"])
        self.assertTrue(career_call["kwargs"]["random_suits_ai"])
        call = self._random_call()
        self.assertFalse(call["random_helmets_ai"])
        self.assertTrue(call["random_suits_ai"])
        self.assertFalse((self.paints / "helmet_9700.tga").exists())
        self.assertTrue((self.paints / "suit_9700.tga").exists())

    def test_career_suits_work_without_the_ordinary_suit_switches(self):
        self._run(
            _session(),
            career_ai_paint_source="random",
            random_suits=False,
            random_suits_ai=False,
            random_suits_real_drivers=False,
            career_ai_suits=True,
        )
        call = self._random_call()
        self.assertTrue(call["random_suits"])
        self.assertTrue(call["random_suits_ai"])
        self.assertFalse(call["random_suits_real_drivers"])
        self.assertTrue((self.paints / "suit_9700.tga").exists())
        self.assertFalse((self.paints / "suit_12345.tga").exists())

    def test_career_ai_are_excluded_from_the_general_pool(self):
        self._run(_session(), career_ai_paint_source="random", tp_fallback_mode="online", tp_collection_pool_sources="555")
        (general_call,) = self._general_calls()
        self.assertFalse(general_call["ai"])
        self.assertFalse(general_call["kwargs"]["random_helmets_ai"])
        self.assertFalse(general_call["kwargs"]["random_suits_ai"])
        self.assertTrue(general_call["real"])
        self.assertEqual(general_call["kwargs"]["leftover_note"], "the public showroom, then your local pool, fill the rest")

    def test_general_collections_only_does_not_block_career_random(self):
        self._run(
            _session(),
            career_ai_paint_source="random",
            tp_fallback_mode="online",
            tp_collection_pool_sources="555",
            tp_collection_pool_allow_showroom_fallback=False,
        )
        (general_call,) = self._general_calls()
        self.assertEqual(general_call["kwargs"]["leftover_note"], "they keep their current paint")
        self.assertEqual(self.calls["local"], [])
        (showroom_call,) = self.calls["showroom"]
        self.assertTrue(showroom_call["enable_ai"])
        self.assertTrue(showroom_call["random_helmets_ai"])
        # Real drivers stay blocked by the collections-only general pool.
        self.assertFalse(showroom_call["enable_real_drivers"])
        self.assertFalse(showroom_call["random_helmets_real_drivers"])
        self.assertFalse(showroom_call["random_suits_real_drivers"])
        self.assertTrue((self.paints / CAR / "car_9700.tga").exists())
        self.assertFalse((self.paints / CAR / "car_12345.tga").exists())

    def test_general_collections_only_with_career_collections_only_runs_no_random_pass(self):
        self._run(
            _session(),
            career_ai_paint_source="collections",
            tp_fallback_mode="online",
            tp_collection_pool_sources="555",
            tp_collection_pool_allow_showroom_fallback=False,
        )
        self.assertEqual(self.calls["showroom"], [])
        self.assertEqual(self.calls["local"], [])

    def test_legacy_parameters_still_work(self):
        self._run(_session(), career_ai_paint_source=None, career_ai_helmets=None, career_ai_suits=None, random_fallback_career_ai=False)
        self.assertEqual(self._career_calls(), [])
        self.assertFalse(self._random_call()["enable_ai"])

    def test_legacy_parameters_with_a_list_mean_collections_then_random(self):
        self._run(
            _session(),
            career_ai_paint_source=None,
            career_ai_helmets=None,
            career_ai_suits=None,
            random_fallback_career_ai=True,
            random_helmets_ai=False,
            random_suits_ai=True,
        )
        (career_call,) = self._career_calls()
        self.assertFalse(career_call["kwargs"]["random_helmets_ai"])
        self.assertTrue(career_call["kwargs"]["random_suits_ai"])
        self.assertTrue(self._random_call()["enable_ai"])


class OrdinarySessionUnchangedTests(_FakePassesMixin, unittest.TestCase):
    def test_ordinary_ai_use_the_ordinary_switches_in_local_mode(self):
        for mode in APP.CAREER_AI_PAINT_SOURCES:
            self.calls = {"collection": [], "local": [], "showroom": []}
            with self.subTest(mode=mode):
                self._run(
                    _session(roster_name=""),
                    career_ai_paint_source=mode,
                    career_ai_helmets=False,
                    random_fallback_ai=True,
                    random_helmets_ai=True,
                    random_suits_ai=False,
                    random_suits=True,
                )
                self.assertEqual(self.calls["collection"], [])
                call = self._random_call()
                self.assertTrue(call["enable_ai"])
                self.assertTrue(call["random_helmets_ai"])
                self.assertFalse(call["random_suits_ai"])
                self.assertTrue(call["random_helmets"])
                self.assertTrue(call["random_suits"])
                self.assertTrue(call["random_suits_real_drivers"])

    def test_ordinary_general_collections_only_blocks_the_random_pass(self):
        with self.assertLogs(level="INFO") as captured:
            self._run(
                _session(roster_name=""),
                career_ai_paint_source="random",
                tp_fallback_mode="online",
                tp_collection_pool_sources="555",
                tp_collection_pool_allow_showroom_fallback=False,
                tp_collection_pool_repeat_when_strict=False,
            )
        (general_call,) = self._general_calls()
        self.assertTrue(general_call["ai"])
        self.assertTrue(general_call["kwargs"]["random_helmets_ai"])
        self.assertEqual(self.calls["showroom"], [])
        self.assertEqual(self.calls["local"], [])
        text = "\n".join(captured.output)
        self.assertIn("drivers the collections cannot cover keep their current paint", text)
        self.assertNotIn("will be reused", text)

    def test_collections_only_with_repeat_says_paints_repeat(self):
        with self.assertLogs(level="INFO") as captured:
            self._run(
                _session(roster_name=""),
                tp_fallback_mode="online",
                tp_collection_pool_sources="555",
                tp_collection_pool_allow_showroom_fallback=False,
                tp_collection_pool_repeat_when_strict=True,
            )
        self.assertIn("collection paints are repeated when they run out", "\n".join(captured.output))

    def test_ordinary_online_showroom_flags(self):
        self._run(_session(roster_name=""), tp_fallback_mode="online", random_fallback_ai=False, random_helmets_ai=False)
        (call,) = self.calls["showroom"]
        self.assertFalse(call["enable_ai"])
        self.assertFalse(call["random_helmets_ai"])
        self.assertTrue(call["random_suits_ai"])
        self.assertTrue(call["enable_real_drivers"])


class CareerKeepTests(_FakePassesMixin, unittest.TestCase):
    def test_race_one_remembers_the_paints_without_preserving_them(self):
        saved = self._run(_session(), career_ai_paint_source="collections_then_random", career_ai_keep_random_liveries=True)
        career_items = [item for item in saved if item.download_id.user_id in {9700, 9701}]
        self.assertTrue(career_items)
        self.assertFalse(any(item.download_id.preserve_on_cleanup for item in career_items))
        jay_car = next(item for item in career_items if item.download_id.user_id == 9701 and item.download_id.paint_type is APP.PaintType.CAR)
        steve_car = next(item for item in career_items if item.download_id.user_id == 9700 and item.download_id.paint_type is APP.PaintType.CAR)
        self.assertEqual(jay_car.download_id.tp_source, "collection")
        self.assertEqual(steve_car.download_id.tp_source, "random_pool")
        overrides = APP.load_driver_paint_overrides()
        sources = {(entry["scope"], entry["kind"]): entry["source"] for entry in overrides.values()}
        self.assertEqual(sources[("career:jay scullin", "car")], "career_collection")
        self.assertEqual(sources[("career:steve myers", "car")], "career_random")

    def test_off_keeps_nothing(self):
        self._run(_session(), career_ai_paint_source="off", career_ai_keep_random_liveries=True)
        self.assertEqual(APP.load_driver_paint_overrides(), {})

    def test_the_next_race_brings_the_kept_paints_back(self):
        self._run(_session(), career_ai_paint_source="collections_then_random", career_ai_keep_random_liveries=True)
        self.calls = {"collection": [], "local": [], "showroom": []}
        saved = self._run(_session(session_id=1), career_ai_paint_source="collections_then_random", career_ai_keep_random_liveries=True)
        jay_car = next(
            item for item in saved
            if item.download_id.user_id == 9701 and item.download_id.paint_type is APP.PaintType.CAR
        )
        self.assertTrue(jay_car.download_id.preserve_on_cleanup)
        self.assertEqual(jay_car.download_id.tp_source, "career_collection")


class MissingCacheReplacedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="nishizumi-751-cache-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.overrides_path = self.tmp / "overrides.json"
        self.cache_root = self.tmp / "cache"
        self.paints = self.tmp / "paint"
        for name, value in (
            ("default_driver_paint_overrides_path", lambda: self.overrides_path),
            ("default_driver_paint_override_cache_dir", lambda: self.cache_root),
        ):
            patcher = mock.patch.object(APP, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _car(self, session, name, scheme, payload):
        user = _user(session, name)
        car_dir = self.paints / CAR
        car_dir.mkdir(parents=True, exist_ok=True)
        path = car_dir / f"car_{user.user_id}.tga"
        path.write_bytes(payload)
        download_id = APP.DownloadId(user_id=user.user_id, directory=CAR, paint_type=APP.PaintType.CAR, tp_scheme_id=scheme, tp_source="random_pool")
        return APP.SavedFile(session_id=session.session_id, download_id=download_id, file_path=path)

    def _jay_entry(self):
        return next(entry for entry in APP.load_driver_paint_overrides().values() if entry.get("scope") == "career:jay scullin")

    def test_a_kept_paint_with_a_missing_cache_is_replaced(self):
        session = _session()
        APP.remember_career_ai_random_liveries(session, [self._car(session, "Jay Scullin", "first", b"first")])
        self.assertEqual(self._jay_entry()["scheme_id"], "first")
        shutil.rmtree(self.cache_root)
        logs = APP.remember_career_ai_random_liveries(session, [self._car(session, "Jay Scullin", "second", b"second")])
        self.assertIn("kept 1", logs[0])
        self.assertEqual(self._jay_entry()["scheme_id"], "second")
        self.assertIsNotNone(APP._driver_paint_override_cached_entry(self._jay_entry()))

    def test_a_kept_paint_with_its_cache_stays(self):
        session = _session()
        APP.remember_career_ai_random_liveries(session, [self._car(session, "Jay Scullin", "first", b"first")])
        self.assertEqual(APP.remember_career_ai_random_liveries(session, [self._car(session, "Jay Scullin", "second", b"second")]), [])
        self.assertEqual(self._jay_entry()["scheme_id"], "first")


class CollectionPassTests(unittest.TestCase):
    """The real apply_tp_collection_pool_fallbacks with its downloads faked."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="nishizumi-751-pass-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.paints = self.tmp / "paint"
        self.items = {}
        self.bad_ids = set()
        self.direct_calls = []
        self.callbacks = []
        mapping = ("mx5 mx52016", {"mid": 67})
        for patcher in (
            mock.patch.object(APP, "default_tp_collection_pool_dir", lambda: self.tmp / "pool"),
            mock.patch.object(APP, "reconcile_tp_collection_pool_cache", lambda *a, **k: (0, 0, 0)),
            mock.patch.object(APP, "fetch_tp_collection_pool", lambda ids, *a, **k: {cid: list(self.items.get(cid, [])) for cid in ids}),
            mock.patch.object(APP, "_tp_showroom_mapping_entry_for_directory", lambda directory, mapping_path=None: mapping),
            mock.patch.object(APP, "_apply_cached_tp_collection_item_for_user", self._fake_cached),
            mock.patch.object(APP, "_tp_collection_public_direct_result", self._fake_direct),
            mock.patch.object(APP.random, "choice", lambda seq: seq[0]),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    @staticmethod
    def _item(scheme_id, mid):
        return {"id": str(scheme_id), "car_make": str(mid), "type": "paint", "title": f"paint {scheme_id}", "_nishizumi_collection_id": "999"}

    def _fake_cached(self, *, session, user, paints_dir, collection_pool_dir, item, kind):
        scheme_id = APP._tp_collection_scheme_id(item)
        if scheme_id in self.bad_ids:
            return []
        paint_type = {"car": APP.PaintType.CAR, "helmet": APP.PaintType.HELMET, "suit": APP.PaintType.SUIT}[kind]
        folder = paints_dir / (CAR if kind == "car" else "")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{kind}_{user.user_id}.tga"
        path.write_bytes(b"x")
        download_id = APP.DownloadId(
            user_id=user.user_id, directory=user.directory, paint_type=paint_type, tp_scheme_id=scheme_id, tp_source="collection"
        )
        return [APP.SavedFile(session_id=session.session_id, download_id=download_id, file_path=path)]

    def _fake_direct(self, *, item, kind, directory):
        self.direct_calls.append(APP._tp_collection_scheme_id(item))
        return None

    def _run(self, **overrides):
        kwargs = dict(
            session=_session(),
            saved=[],
            paints_dir=self.paints,
            temp_dir=self.tmp / "temp",
            collection_ids=["999"],
            enable_real_drivers=False,
            enable_ai=True,
            sync_my_livery_from_server=False,
            random_helmets=True,
            random_suits=True,
            random_helmets_ai=True,
            random_suits_ai=True,
            disable_random_for_local_user=True,
            saved_callback=lambda items, code: self.callbacks.append((list(items), code)),
            strict_collection_only=True,
            allow_repeating_when_exhausted=False,
            log_label="Career collections",
            leftover_note="random paints fill the rest",
        )
        kwargs.update(overrides)
        return APP.apply_tp_collection_pool_fallbacks(**kwargs)

    def test_one_collection_callback_per_driver(self):
        self.items["999"] = [self._item(1001, 67), self._item(1002, 67), self._item(2001, 118), self._item(2002, 118), self._item(3001, 119), self._item(3002, 119)]
        saved, logs, summary = self._run()
        self.assertEqual(len(self.callbacks), 2)
        self.assertEqual({code for _items, code in self.callbacks}, {"collection"})
        for items, _code in self.callbacks:
            self.assertEqual(len({item.download_id.user_id for item in items}), 1)
            self.assertEqual(
                {item.download_id.paint_type for item in items},
                {APP.PaintType.CAR, APP.PaintType.HELMET, APP.PaintType.SUIT},
            )
        self.assertEqual(len(saved), 6)
        self.assertEqual((summary.attempted_targets, summary.applied_targets), (2, 2))
        self.assertIn("Career collections: cars 2/2 (2 cached, 0 downloaded).", logs)
        self.assertIn("Career collections: helmets 2/2 (2 cached, 0 downloaded).", logs)
        self.assertIn("Career collections: collection 999 has 6 paint(s): 2 car, 2 helmet, 2 suit.", logs)

    def test_summary_lines_for_missing_kinds_and_repeats(self):
        self.items["999"] = [self._item(1001, 67)]
        with self.assertLogs(level="DEBUG") as captured:
            _saved, logs, summary = self._run(allow_repeating_when_exhausted=True)
            logging.debug("end")
        self.assertIn("Career collections: cars 2/2 (2 cached, 0 downloaded; repeated: 1 usable car paint for 2 drivers).", logs)
        self.assertIn("Career collections: helmets 0/2: these collections have no usable helmet; random paints fill the rest.", logs)
        self.assertIn("Career collections: suits 0/2: these collections have no usable suit; random paints fill the rest.", logs)
        self.assertEqual(summary.repeated_source_uses, 1)
        self.assertFalse(any("will be left unchanged" in line for line in logs))
        self.assertFalse(any("This no-browser copy" in line for line in logs))
        # Per-driver details are still in the verbose log.
        self.assertTrue(any("found no usable helmet" in line for line in captured.output))
        self.assertTrue(any("reused an already used car source" in line for line in captured.output))

    def test_exhausted_and_strict_skip_are_summarized(self):
        self.items["999"] = [self._item(1001, 67), self._item(2001, 118)]
        _saved, logs, _summary = self._run(leftover_note="they keep iRacing's default paint", random_suits=False)
        self.assertIn(
            "Career collections: cars 1/2 (1 cached, 0 downloaded): 1 left after the collections ran out; they keep iRacing's default paint.",
            logs,
        )
        self.assertIn(
            "Career collections: helmets 1/2 (1 cached, 0 downloaded): 1 skipped because their car paint did not come from the collections; "
            "they keep iRacing's default paint.",
            logs,
        )
        self.assertFalse(any(line.startswith("Career collections: suits") for line in logs))

    def test_a_failed_pick_is_retried_with_another_candidate(self):
        self.bad_ids = {"1001"}
        self.items["999"] = [self._item(1001, 67), self._item(1002, 67)]
        saved, logs, summary = self._run(random_helmets=False, random_suits=False, allow_repeating_when_exhausted=True)
        cars = sorted((item.download_id.user_id, item.download_id.tp_scheme_id) for item in saved)
        self.assertEqual(cars, [(9700, "1002"), (9701, "1002")])
        # The failing item is tried once in the pass, not again for the second driver.
        self.assertEqual(self.direct_calls, ["1001"])
        self.assertEqual(summary.applied_targets, 2)
        self.assertIn("Career collections: cars 2/2 (2 cached, 0 downloaded; repeated: 2 usable car paints for 2 drivers).", logs)

    def test_a_driver_whose_every_pick_fails_is_counted_as_failed(self):
        self.bad_ids = {"1001", "1002", "1003", "1004"}
        self.items["999"] = [self._item(scheme, 67) for scheme in (1001, 1002, 1003, 1004)]
        saved, logs, summary = self._run(random_helmets=False, random_suits=False)
        self.assertEqual(saved, [])
        # Three picks for the first driver, the last one for the second.
        self.assertEqual(sorted(self.direct_calls), ["1001", "1002", "1003", "1004"])
        self.assertIn("Career collections: cars 0/2: 2 could not be downloaded; random paints fill the rest.", logs)
        self.assertEqual(summary.missing_source_targets, 2)
        self.assertEqual(self.callbacks, [])

    def test_a_car_model_missing_from_the_collections(self):
        self.items["999"] = [self._item(1001, 42)]
        _saved, logs, _summary = self._run(random_helmets=False, random_suits=False)
        self.assertIn(
            f"Career collections: cars 0/2: 2 with no usable paint for {CAR} in these collections; random paints fill the rest.",
            logs,
        )


class SharedCollectionCacheTests(unittest.TestCase):
    def test_a_pass_keeps_the_other_lists_cache(self):
        tmp = Path(tempfile.mkdtemp(prefix="nishizumi-751-reconcile-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        pool = tmp / "pool"
        for collection_id in ("555", "999", "123"):
            (pool / collection_id).mkdir(parents=True)
            (pool / collection_id / "car.tga").write_bytes(b"x")
        with mock.patch.object(APP, "default_tp_collection_pool_dir", lambda: pool), mock.patch.object(
            APP, "fetch_tp_collection_pool", lambda ids, *a, **k: {cid: [] for cid in ids}
        ):
            APP.apply_tp_collection_pool_fallbacks(
                session=_session(),
                saved=[],
                paints_dir=tmp / "paint",
                temp_dir=tmp / "temp",
                collection_ids=["999"],
                enable_real_drivers=False,
                enable_ai=True,
                sync_my_livery_from_server=False,
                keep_cached_collection_ids=["555"],
            )
        self.assertEqual(sorted(child.name for child in pool.iterdir()), ["555", "999"])


if __name__ == "__main__":
    unittest.main()
