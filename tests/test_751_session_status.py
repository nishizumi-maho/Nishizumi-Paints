import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "Nishizumi_Paintsv6_nobrowser.py"
SPEC = importlib.util.spec_from_file_location("nishizumi_paints_751_session_status_test_module", MODULE_PATH)
APP = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = APP
SPEC.loader.exec_module(APP)


CAR = "mx5 mx52016"
LOCAL_ID = 697744
REAL_ID = 123456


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


def _session(ai_drivers, roster_name="Career Roster", session_id=0, track="virginia 2022 south", real_driver=False):
    weekend = {"SessionID": session_id, "SubSessionID": 0, "AIRosterName": roster_name, "AIRosterID": None, "TrackName": track}
    drivers = [_driver(0, LOCAL_ID, "Local Driver", 36, is_ai=False)]
    if real_driver:
        drivers.append(_driver(1, REAL_ID, "Real Rival", 7, is_ai=False))
    for index, (user_id, name) in enumerate(ai_drivers, start=len(drivers)):
        drivers.append(_driver(index, user_id, name, 10 + index))
    driver_info = {"DriverCarIdx": 0, "DriverUserID": LOCAL_ID, "Drivers": drivers}
    return APP._build_session_from_parts(weekend, driver_info)


def _career(**kwargs):
    return _session([(9700, "Steve Myers"), (9701, "Jay Scullin")], **kwargs)


def _user(session, name):
    return next(user for user in session.users if user.display_name == name)


def _row(rows, user_id):
    return next(row for row in rows if row.iracing_id == user_id)


class _TmpDirs(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp(prefix="np-751-status-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        self.tmp = tmp
        self.paints = tmp / "paint"
        self.overrides_path = tmp / "overrides.json"
        self.cache_root = tmp / "cache"
        for patcher in (
            mock.patch.dict(os.environ, {"APPDATA": str(tmp / "appdata")}),
            mock.patch.object(APP, "default_driver_paint_overrides_path", lambda: self.overrides_path),
            mock.patch.object(APP, "default_driver_paint_override_cache_dir", lambda: self.cache_root),
            mock.patch.object(APP, "remember_previous_paint_file", lambda *a, **k: False),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def saved(self, session, user_id, paint_type=None, *, source="", preserve=False, scheme="", payload=b"paint", is_team=False):
        paint_type = paint_type or APP.PaintType.CAR
        download_id = APP.DownloadId(
            user_id=user_id,
            directory=CAR,
            paint_type=paint_type,
            is_team_paint=is_team,
            preserve_on_cleanup=preserve,
            tp_scheme_id=scheme,
            tp_source=source,
        )
        path = APP.save_path_for(download_id, self.paints)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return APP.SavedFile(session_id=session.session_id, download_id=download_id, file_path=path)

    def entry(self, user, kind="car", *, scheme, source):
        value = {
            "user_id": user.user_id,
            "kind": kind,
            "directory": user.directory if kind == "car" else "",
            "scheme_id": scheme,
            "title": "",
            "source_link": "",
            "source": source,
        }
        if user.override_scope:
            value["scope"] = user.override_scope
        return value

    def store_entries(self, *entries):
        overrides = {}
        for value in entries:
            normalized = APP._normalize_driver_paint_override_entry(value)
            overrides[APP._driver_paint_override_key_for_entry(normalized)] = normalized
        APP.save_driver_paint_overrides(overrides)


class StatusTableTests(unittest.TestCase):
    def test_every_code_has_a_label_colour_order_and_done_classification(self):
        codes = set(APP.SESSION_STATUS_META)
        self.assertEqual(set(APP.SESSION_STATUS_COLORS), codes)
        self.assertEqual(set(APP.SESSION_STATUS_ORDER), codes)
        self.assertEqual(len(APP.SESSION_STATUS_ORDER), len(codes))
        for code in codes:
            icon, label = APP._session_status_meta(code)
            self.assertTrue(icon and label and icon != "?", code)
            self.assertNotEqual(code in APP.FIELD_STATUS_DONE_CODES, code in APP.FIELD_STATUS_ACTIVE_CODES, code)
        self.assertEqual(APP.FIELD_STATUS_ACTIVE_CODES, {"queued", "downloading"})
        for code, _text in APP.SESSION_STATUS_LEGEND:
            self.assertIn(code, codes)
        for code in APP.CAREER_KEPT_STATUS_BY_SOURCE.values():
            self.assertIn(code, codes)

    def test_new_codes_and_labels(self):
        self.assertEqual(APP._session_status_meta("override"), ("◆", "Fixed"))
        self.assertEqual(APP._session_status_meta("collection"), ("▣", "Collection"))
        self.assertEqual(APP._session_status_meta("career_kept_collection"), ("★", "Kept · collection"))
        self.assertEqual(APP._session_status_meta("career_kept_random"), ("★", "Kept · random"))
        self.assertEqual(
            APP.CAREER_KEPT_STATUS_BY_SOURCE,
            {"career_collection": "career_kept_collection", "career_random": "career_kept_random"},
        )

    def test_colours_that_must_differ_do_differ(self):
        colors = APP.SESSION_STATUS_COLORS
        self.assertEqual(colors["override"], "#ad1457")
        self.assertEqual(colors["collection"], "#00796b")
        self.assertEqual(colors["career_kept_random"], "#6d4c41")
        self.assertEqual(colors["driver_paint"], colors["downloaded"])
        self.assertEqual(colors["replay"], "#455a64")
        for first, second in (
            ("override", "downloaded"),
            ("override", "team_paint"),
            ("override", "career_kept_random"),
            ("override", "career_kept_collection"),
            ("collection", "fallback_online"),
            ("collection", "fallback_local"),
            ("collection", "downloaded"),
            ("career_kept_random", "fallback_local"),
            ("replay", "fallback_online"),
            ("driver_paint", "downloading"),
        ):
            self.assertNotEqual(colors[first], colors[second], (first, second))

    def test_new_codes_count_as_done_and_win_the_row_status(self):
        session = _career()
        statuses = {
            _user(session, "Steve Myers").effective_target_key(): {"car": "career_kept_random", "suit": "collection", "helmet": "career_kept_collection"},
            _user(session, "Jay Scullin").effective_target_key(): {"car": "missing", "suit": "collection", "helmet": "fallback_local"},
        }
        rows = APP.build_session_driver_rows(session, statuses)
        steve = _row(rows, 9700)
        jay = _row(rows, 9701)
        self.assertEqual((steve.status_code, steve.status_text), ("career_kept_random", "Kept · random"))
        self.assertEqual(jay.status_code, "collection")
        done, total = APP.session_paint_progress([steve, jay])
        self.assertEqual((done, total), (6, 6))
        self.assertTrue(steve.is_career_ai)
        self.assertFalse(_row(rows, LOCAL_ID).is_career_ai)

    def test_reason_texts_for_fixed_kept_and_collection(self):
        session = _career()
        jay = _user(session, "Jay Scullin")
        fixed = APP._session_asset_reason_text(session, jay, "car", "override")
        self.assertIn("fixed paint set on the Session tab", fixed)
        kept = APP._session_asset_reason_text(session, jay, "car", "career_kept_random")
        self.assertIn("Kept from an earlier race of this career".lower(), kept.lower())
        self.assertIn("Forget", kept)
        self.assertIn("collection", APP._session_asset_reason_text(session, jay, "car", "career_kept_collection"))
        self.assertIn("collections", APP._session_asset_reason_text(session, jay, "car", "collection"))

    def test_callable_status_codes_skip_files_that_return_none(self):
        session = _career()
        steve = _user(session, "Steve Myers")
        download_id = APP.DownloadId(user_id=9700, directory=CAR, paint_type=APP.PaintType.CAR)
        item = APP.SavedFile(session_id=session.session_id, download_id=download_id, file_path=Path("car_9700.tga"))
        statuses = {}
        APP._apply_saved_file_statuses(session, statuses, [item], lambda _item: None)
        self.assertEqual(statuses, {})
        APP._apply_saved_file_statuses(session, statuses, [item], lambda _item: "collection")
        self.assertEqual(statuses[steve.effective_target_key()]["car"], "collection")


class FinalStatusMatrixTests(_TmpDirs):
    def final_car_code(self, item, *, server, mode="local", session=None):
        session = session or _career()
        statuses = APP.build_session_final_statuses(
            session,
            wanted_items=[],
            server_saved=[item] if server else [],
            fallback_saved=[] if server else [item],
            sync_my_livery_from_server=True,
            fallback_mode=mode,
        )
        return statuses[_user(session, "Steve Myers").effective_target_key()]["car"]

    def test_preserved_files_by_source(self):
        session = _career()
        for source in ("manual", "random", "local_file", "random_pool", "fallback_online", "collection", "current_session"):
            for server in (True, False):
                item = self.saved(session, 9700, source=source, preserve=True, scheme="1")
                self.assertEqual(self.final_car_code(item, server=server, session=session), "override", (source, server))
        for source, expected in (("career_collection", "career_kept_collection"), ("career_random", "career_kept_random")):
            for server in (True, False):
                item = self.saved(session, 9700, source=source, preserve=True, scheme="1")
                self.assertEqual(self.final_car_code(item, server=server, session=session), expected, (source, server))

    def test_preserved_file_without_a_source_is_not_fixed(self):
        session = _career()
        server_item = self.saved(session, 9700, preserve=True)
        self.assertEqual(self.final_car_code(server_item, server=True, session=session), "driver_paint")
        fallback_item = self.saved(session, 9700, preserve=True)
        self.assertEqual(self.final_car_code(fallback_item, server=False, mode="online", session=session), "fallback_online")

    def test_fallback_files_by_source_not_by_mode(self):
        session = _career()
        cases = (
            ("collection", "local", "collection"),
            ("collection", "online", "collection"),
            ("career_collection", "local", "collection"),
            ("random_pool", "online", "fallback_local"),
            ("local_ai_roster", "online", "fallback_local"),
            ("fallback_online", "local", "fallback_online"),
            ("showroom_direct", "local", "fallback_online"),
            ("", "local", "fallback_local"),
            ("", "online", "fallback_online"),
        )
        for source, mode, expected in cases:
            item = self.saved(session, 9700, source=source)
            self.assertEqual(self.final_car_code(item, server=False, mode=mode, session=session), expected, (source, mode))

    def test_career_random_uses_its_scheme_to_tell_local_from_online(self):
        session = _career()
        local_item = self.saved(session, 9700, source="career_random", scheme="pool:abc")
        online_item = self.saved(session, 9700, source="career_random", scheme="123456")
        self.assertEqual(self.final_car_code(local_item, server=False, mode="online", session=session), "fallback_local")
        self.assertEqual(self.final_car_code(online_item, server=False, mode="local", session=session), "fallback_online")

    def test_trading_paints_files_keep_the_same_code_during_and_after_the_pass(self):
        session = _career()
        item = self.saved(session, LOCAL_ID)
        progress = APP._session_server_saved_status_code(item, False)
        statuses = APP.build_session_final_statuses(session, [], [item], [], sync_my_livery_from_server=True)
        self.assertEqual(progress, "driver_paint")
        self.assertEqual(statuses[_user(session, "Local Driver").effective_target_key()]["car"], progress)

    def test_override_entries_report_the_kept_code(self):
        session = _career()
        steve = _user(session, "Steve Myers")
        jay = _user(session, "Jay Scullin")
        for user, source in ((steve, "career_random"), (jay, "local_file")):
            entry = self.entry(user, scheme=f"s-{user.user_id}", source=source)
            item = self.saved(session, user.user_id, payload=f"cached {user.user_id}".encode())
            APP.cache_saved_driver_paint_override([item], entry)
            APP.remember_driver_paint_override(entry)
        reported = []
        APP.apply_driver_paint_overrides(
            session=session,
            saved=[],
            paints_dir=self.paints,
            saved_callback=lambda items, code: reported.append((items[0].download_id.user_id, code)),
        )
        self.assertEqual(sorted(reported), [(9700, "career_kept_random"), (9701, "override")])

    def test_restored_paint_status_codes(self):
        session = _career()
        steve = _user(session, "Steve Myers")
        collection = [self.saved(session, 9700, source="collection")]
        self.assertEqual(APP.restored_paint_status_code_for_saved_items(session, steve, "car", collection), "collection")
        kept_random = [self.saved(session, 9700, source="career_random", scheme="pool:x")]
        self.assertEqual(APP.restored_paint_status_code_for_saved_items(session, steve, "car", kept_random), "fallback_local")

    def test_kept_random_paints_can_be_favorited_and_blocked(self):
        local_entry = {"kind": "car", "directory": CAR, "source": "career_random", "scheme_id": "pool:abc"}
        online_entry = {"kind": "car", "directory": CAR, "source": "career_random", "scheme_id": "123456"}
        local = APP._random_preference_entry_from_driver_current_entry(local_entry, "career_kept_random")
        online = APP._random_preference_entry_from_driver_current_entry(online_entry, "career_kept_random")
        self.assertIsNotNone(local)
        self.assertIsNotNone(online)
        self.assertNotEqual(local, online)
        collection_entry = {"kind": "car", "directory": CAR, "source": "career_collection", "scheme_id": "123456"}
        self.assertIsNone(APP._random_preference_entry_from_driver_current_entry(collection_entry, "career_kept_collection"))


class ServiceRelabelTests(_TmpDirs):
    def service_for(self, session, last_saved):
        service = APP.DownloaderService(APP.AppConfig())
        rows = APP.build_session_driver_rows(session, APP.build_session_stage_statuses(session, [], True))
        service._update_runtime_snapshot(session, last_saved, LOCAL_ID, session_rows=rows)
        return service, rows

    def race_one_files(self, race_one):
        steve = _user(race_one, "Steve Myers")
        jay = _user(race_one, "Jay Scullin")
        self.store_entries(
            self.entry(steve, scheme="pool:steve", source="career_random"),
            self.entry(jay, scheme="555", source="career_collection"),
            self.entry(jay, "helmet", scheme="pool:jay-helmet", source="career_random"),
        )
        return [
            self.saved(race_one, 9700, source="career_random", preserve=True, scheme="pool:steve"),
            self.saved(race_one, 9701, source="career_collection", preserve=True, scheme="555"),
            self.saved(race_one, 9701, APP.PaintType.HELMET, source="career_random", preserve=True, scheme="pool:jay-helmet"),
        ]

    def progress_rows(self, service, session, base_saved):
        rows = APP.build_session_driver_rows(session, APP.build_session_stage_statuses(session, [], True))
        service._update_runtime_progress_snapshot(session, base_saved, LOCAL_ID, rows, rows)
        return service.get_runtime_snapshot().session_rows

    def test_stale_career_files_are_not_marked_in_an_ordinary_ai_race(self):
        race_one = _career()
        stale = self.race_one_files(race_one)
        service, _rows = self.service_for(race_one, stale)
        ordinary = _session([(9700, "Steve Myers"), (9701, "Jay Scullin")], roster_name="", session_id=12, track="lime rock")
        rows = self.progress_rows(service, ordinary, stale)
        for user_id in (9700, 9701):
            row = _row(rows, user_id)
            for code in (row.car_status_code, row.helmet_status_code, row.suit_status_code):
                self.assertNotIn(code, {"override", "career_kept_random", "career_kept_collection"}, user_id)
        merged, merged_rows = service.merge_runtime_manual_overrides(ordinary, [], rows)
        self.assertEqual(merged, [])
        self.assertNotIn("career_kept_random", {row.car_status_code for row in merged_rows})

    def test_renumbered_career_roster_only_marks_the_driver_whose_paint_it_is(self):
        race_one = _career()
        stale = self.race_one_files(race_one)
        service, _rows = self.service_for(race_one, stale)
        # Same SessionID 0; Steve keeps 9700, Jay moves to 9705 and a new driver gets 9701.
        race_two = _session([(9700, "Steve Myers"), (9701, "Ana Lopez"), (9705, "Jay Scullin")], track="lime rock")
        rows = self.progress_rows(service, race_two, stale)
        self.assertEqual(_row(rows, 9700).car_status_code, "career_kept_random")
        self.assertNotIn(_row(rows, 9701).car_status_code, {"override", "career_kept_collection", "career_kept_random"})
        self.assertNotIn(_row(rows, 9701).helmet_status_code, {"override", "career_kept_collection", "career_kept_random"})
        self.assertEqual(_row(rows, 9705).car_status_code, "missing")
        merged, merged_rows = service.merge_runtime_manual_overrides(race_two, [], rows)
        self.assertEqual([item.download_id.user_id for item in merged], [9700])
        self.assertEqual(_row(merged_rows, 9700).car_status_code, "career_kept_random")

    def test_a_kept_file_with_an_old_scheme_is_not_marked(self):
        race_one = _career()
        stale = self.race_one_files(race_one)
        steve = _user(race_one, "Steve Myers")
        self.store_entries(self.entry(steve, scheme="pool:steve-new", source="career_random"))
        service, _rows = self.service_for(race_one, stale)
        rows = self.progress_rows(service, race_one, stale)
        self.assertNotEqual(_row(rows, 9700).car_status_code, "career_kept_random")

    def test_manual_fixed_paint_stays_fixed_after_a_pass(self):
        session = _career(real_driver=True)
        rival = _user(session, "Real Rival")
        self.store_entries(self.entry(rival, scheme="777", source="manual"))
        manual = self.saved(session, REAL_ID, source="manual", preserve=True, scheme="777")
        service, rows = self.service_for(session, [])
        self.assertTrue(service.register_manual_saved_paints(session, [manual], "override", queue_reapply=False))
        processed_rows = APP.build_session_driver_rows(session, APP.build_session_stage_statuses(session, [], True))
        merged, merged_rows = service.merge_runtime_manual_overrides(session, [], processed_rows)
        self.assertEqual(merged, [manual])
        self.assertEqual(_row(merged_rows, REAL_ID).car_status_code, "override")

    def test_cached_overrides_reload_when_the_file_changes(self):
        session = _career()
        steve = _user(session, "Steve Myers")
        self.assertEqual(APP.load_driver_paint_overrides_cached(), {})
        self.store_entries(self.entry(steve, scheme="pool:steve", source="career_random"))
        self.assertEqual(len(APP.load_driver_paint_overrides_cached()), 1)
        with mock.patch.object(APP, "load_driver_paint_overrides", side_effect=AssertionError("read again")):
            self.assertEqual(len(APP.load_driver_paint_overrides_cached()), 1)


class DropPreserveLabelTests(_TmpDirs):
    def drop_and_read(self, session, user, item, kind="car"):
        service = APP.DownloaderService(APP.AppConfig())
        rows = APP.build_session_driver_rows(session, APP.build_session_stage_statuses(session, [], True))
        service._update_runtime_snapshot(session, [item], LOCAL_ID, session_rows=rows)
        self.assertTrue(service.drop_manual_saved_paint_preserve(session, user.user_id, kind, user.directory, scope=user.override_scope))
        snapshot = service.get_runtime_snapshot()
        self.assertFalse(snapshot.last_saved[0].download_id.preserve_on_cleanup)
        return getattr(_row(snapshot.session_rows, user.user_id), f"{kind}_status_code")

    def test_forget_labels_each_file_by_what_it_is(self):
        session = _career(real_driver=True)
        jay = _user(session, "Jay Scullin")
        steve = _user(session, "Steve Myers")
        rival = _user(session, "Real Rival")
        self.assertEqual(self.drop_and_read(session, jay, self.saved(session, 9701, source="career_collection", preserve=True, scheme="5")), "collection")
        self.assertEqual(self.drop_and_read(session, steve, self.saved(session, 9700, source="career_random", preserve=True, scheme="pool:s")), "fallback_local")
        self.assertEqual(self.drop_and_read(session, steve, self.saved(session, 9700, source="career_random", preserve=True, scheme="4242")), "fallback_online")
        self.assertEqual(self.drop_and_read(session, rival, self.saved(session, REAL_ID, source="manual", preserve=True, scheme="9")), "driver_paint")
        helmet = self.saved(session, 9700, APP.PaintType.HELMET, source="random_pool", preserve=True, scheme="pool:h")
        self.assertEqual(self.drop_and_read(session, steve, helmet, kind="helmet"), "fallback_local")


class CareerCleanupTests(_TmpDirs):
    def cleanup(self, saved, **kwargs):
        service = APP.DownloaderService(APP.AppConfig())
        with self.assertLogs(level="DEBUG") as logs:
            kept = service._cleanup_saved(
                saved=saved,
                keep_my_livery_locally=True,
                preserve_targets={(False, LOCAL_ID)},
                reason="test cleanup",
                paints_root=self.paints,
                **kwargs,
            )
        return kept, "\n".join(logs.output)

    def career_files(self, session):
        return [
            self.saved(session, LOCAL_ID, payload=b"my own paint"),
            self.saved(session, REAL_ID, source="manual", preserve=True, scheme="9"),
            self.saved(session, 9700, source="career_random", preserve=True, scheme="pool:s"),
            self.saved(session, 9700, APP.PaintType.HELMET, source="career_random", preserve=True, scheme="pool:h"),
            self.saved(session, 9701, source="career_collection", preserve=True, scheme="5"),
        ]

    def test_leaving_a_career_session_deletes_career_ai_files_and_keeps_your_own(self):
        session = _career(real_driver=True)
        saved = self.career_files(session)
        kept, log_text = self.cleanup(saved, leaving_session=session)
        self.assertEqual(sorted(item.download_id.user_id for item in kept), sorted([LOCAL_ID, REAL_ID]))
        for item in saved:
            self.assertEqual(item.file_path.exists(), item.download_id.user_id in {LOCAL_ID, REAL_ID}, item.file_path.name)
        self.assertIn("Kept 1 local livery file(s) for your local targets (user 697744)", log_text)
        self.assertIn("Kept 1 other paint file(s)", log_text)
        self.assertIn("INFO:root:test cleanup", log_text)

    def test_a_refresh_of_the_same_race_keeps_the_career_files(self):
        session = _career(real_driver=True)
        saved = self.career_files(session)
        kept, log_text = self.cleanup(saved, leaving_session=session, next_session=_career(real_driver=True))
        self.assertEqual(len(kept), len(saved))
        self.assertTrue(all(item.file_path.exists() for item in saved))
        self.assertIn("DEBUG:root:test cleanup", log_text)
        self.assertIn("Kept 1 local livery file(s)", log_text)
        self.assertIn("Kept 4 other paint file(s)", log_text)

    def test_next_race_with_other_drivers_releases_only_the_drivers_that_left(self):
        session = _career(real_driver=True)
        saved = self.career_files(session)
        next_race = _session([(9700, "Steve Myers"), (9701, "Ana Lopez")], track="lime rock")
        kept, _log_text = self.cleanup(saved, leaving_session=session, next_session=next_race)
        kept_ids = sorted((item.download_id.user_id, item.download_id.paint_type.value) for item in kept)
        self.assertIn((9700, "car"), kept_ids)
        self.assertIn((9700, "helmet"), kept_ids)
        self.assertNotIn(9701, {item.download_id.user_id for item in kept})

    def test_leaving_an_ordinary_session_keeps_preserved_files(self):
        ordinary = _session([(9700, "Steve Myers")], roster_name="", session_id=5)
        saved = [self.saved(ordinary, 9700, source="manual", preserve=True, scheme="1")]
        kept, _log_text = self.cleanup(saved, leaving_session=ordinary)
        self.assertEqual(kept, saved)
        self.assertTrue(saved[0].file_path.exists())


class PaintHistorySameBytesTests(_TmpDirs):
    def setUp(self):
        super().setUp()
        self.remembered = []
        patcher = mock.patch.object(APP, "remember_previous_paint_file", lambda path, *a, **k: self.remembered.append(path) or True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_copying_the_same_bytes_again_keeps_no_history_copy(self):
        source = self.tmp / "source.tga"
        source.write_bytes(b"same paint")
        download_id = APP.DownloadId(user_id=9700, directory=CAR, paint_type=APP.PaintType.CAR)
        session_id = APP.SessionId(0, 0)
        destination = APP.save_path_for(download_id, self.paints)
        APP._copy_source_file_to_saved_targets(source, session_id, download_id, self.paints)
        self.assertEqual(self.remembered, [destination])
        APP._copy_source_file_to_saved_targets(source, session_id, download_id, self.paints)
        self.assertEqual(self.remembered, [destination])
        source.write_bytes(b"another paint")
        APP._copy_source_file_to_saved_targets(source, session_id, download_id, self.paints)
        self.assertEqual(self.remembered, [destination, destination])
        self.assertEqual(destination.read_bytes(), b"another paint")

    def test_cached_copy_with_the_same_bytes_keeps_no_history_copy(self):
        source = self.tmp / "cached.tga"
        source.write_bytes(b"cached paint")
        download_id = APP.DownloadId(user_id=9700, directory=CAR, paint_type=APP.PaintType.CAR)
        destination = APP.save_path_for(download_id, self.paints)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(b"cached paint")
        self.assertIsNotNone(APP._copy_cached_file_to_saved_target(source, download_id, APP.SessionId(0, 0), self.paints))
        self.assertEqual(self.remembered, [])
        destination.write_bytes(b"older paint")
        APP._copy_cached_file_to_saved_target(source, download_id, APP.SessionId(0, 0), self.paints)
        self.assertEqual(self.remembered, [destination])


class CareerLeftoverCleanupTests(_TmpDirs):
    def write(self, path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return path

    def test_only_files_identical_to_cached_career_paints_are_removed_once(self):
        self.write(self.cache_root / "car" / "career_jay_scullin" / "mx5_mx52016" / "555" / "car.tga", b"jay car paint")
        self.write(self.cache_root / "car" / "career_jay_scullin" / "mx5_mx52016" / "555" / "car_spec.mip", b"jay spec")
        self.write(self.cache_root / "helmet" / "career_steve_myers" / "driver" / "1" / "helmet.tga", b"steve helmet")
        self.write(self.cache_root / "car" / "123456" / "mx5_mx52016" / "9" / "car.tga", b"real driver paint")
        car_dir = self.paints / CAR
        removed_expected = {
            self.write(car_dir / "car_9701.tga", b"jay car paint"),
            self.write(car_dir / "car_spec_9701.mip", b"jay spec"),
            self.write(self.paints / "stockcars2" / "chevy" / "car_9702_ss.tga", b"jay car paint"),
            self.write(self.paints / "helmet_9700.tga", b"steve helmet"),
        }
        kept_expected = {
            self.write(car_dir / "car_9703.tga", b"another paint"),
            self.write(car_dir / "car_97010.tga", b"jay car paint"),
            self.write(car_dir / f"car_{LOCAL_ID}.tga", b"jay car paint"),
            self.write(car_dir / "car_team_9701.tga", b"jay car paint"),
            self.write(car_dir / "car_123456.tga", b"real driver paint"),
            self.write(car_dir / "car_9704.tga", b"real driver paint"),
            self.write(self.paints / "suit_9700.tga", b"steve suit"),
            self.write(car_dir / "helmet_9700.tga", b"steve helmet"),
        }
        marker = self.tmp / "appdata" / "Nishizumi-Paints" / APP.CAREER_AI_LEFTOVER_MARKER_FILENAME
        removed = APP.remove_career_ai_leftover_paint_files(self.paints)
        self.assertEqual(set(removed), removed_expected)
        self.assertFalse(any(path.exists() for path in removed_expected))
        self.assertTrue(all(path.exists() for path in kept_expected))
        self.assertTrue(marker.exists())

        again = self.write(car_dir / "car_9701.tga", b"jay car paint")
        self.assertEqual(APP.remove_career_ai_leftover_paint_files(self.paints), [])
        self.assertTrue(again.exists())

        other_paints = self.tmp / "custom-paint"
        other = self.write(other_paints / CAR / "car_9701.tga", b"jay car paint")
        self.assertEqual(APP.remove_career_ai_leftover_paint_files(other_paints), [other])

    def test_without_cached_career_paints_nothing_is_removed(self):
        target = self.write(self.paints / CAR / "car_9701.tga", b"paint")
        self.assertEqual(APP.remove_career_ai_leftover_paint_files(self.paints), [])
        self.assertTrue(target.exists())


if __name__ == "__main__":
    unittest.main()
