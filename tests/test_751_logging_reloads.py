import importlib.util
import logging
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "Nishizumi_Paintsv6_nobrowser.py"
SPEC = importlib.util.spec_from_file_location("nishizumi_paints_751_logging_reloads_test_module", MODULE_PATH)
APP = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = APP
SPEC.loader.exec_module(APP)


CAR = "dallarair18"
SETTLE = 0.1


class _ReloadSdk:
    is_initialized = True
    is_connected = True

    def __init__(self):
        self.reloads = []
        self.times = []
        self.global_reloads = 0
        self._lock = threading.Lock()

    def startup(self):
        return True

    def freeze_var_buffer_latest(self):
        pass

    def reload_texture(self, car_idx):
        with self._lock:
            self.reloads.append(car_idx)
            self.times.append(time.monotonic())

    def reload_all_textures(self):
        self.global_reloads += 1

    def __getitem__(self, key):
        if key == "OkToReloadTextures":
            return True
        raise KeyError(key)


def _session(*car_indices):
    users = {APP.SessionUser(user_id=100 + idx, directory=CAR, car_idx=idx) for idx in car_indices}
    return APP.Session(session_id=APP.SessionId(1, 2), users=users)


def _saved(session, car_idx, paint_type):
    return APP.SavedFile(session.session_id, APP.DownloadId(100 + car_idx, CAR, paint_type), Path("x"))


def _keep_root_logging(testcase):
    root = logging.getLogger()
    handlers = list(root.handlers)

    def restore():
        for handler in list(root.handlers):
            if handler not in handlers:
                root.removeHandler(handler)
        for handler in handlers:
            if handler not in root.handlers:
                root.addHandler(handler)

    testcase.addCleanup(restore)
    testcase.addCleanup(root.setLevel, root.level)
    testcase.addCleanup(setattr, sys, "excepthook", sys.excepthook)
    testcase.addCleanup(setattr, threading, "excepthook", threading.excepthook)


class InstallLoggingTests(unittest.TestCase):
    def setUp(self):
        _keep_root_logging(self)

    def test_install_logging_adds_only_the_queue_handler(self):
        log_queue = APP.BoundedLogQueue()
        service = APP.DownloaderService(APP.AppConfig(verbose=False), log_queue)
        root = logging.getLogger()
        before = list(root.handlers)
        with mock.patch.object(APP, "setup_logging") as setup:
            service._install_logging()
            service._install_logging()  # a restart after a crash must not add a second handler
        setup.assert_not_called()
        added = [handler for handler in root.handlers if handler not in before]
        self.assertFalse(any(isinstance(handler, logging.FileHandler) for handler in root.handlers if handler not in before))
        self.assertEqual(len(added), 1)
        self.assertIsInstance(added[0], APP.QueueLogHandler)
        self.assertIs(added[0].target_queue, log_queue)
        self.assertEqual(root.level, logging.INFO)

    def test_install_logging_follows_the_verbose_setting(self):
        service = APP.DownloaderService(APP.AppConfig(verbose=True))
        root = logging.getLogger()
        before = list(root.handlers)
        with mock.patch.object(APP, "setup_logging") as setup:
            service._install_logging()
        setup.assert_not_called()
        self.assertEqual(root.level, logging.DEBUG)
        self.assertEqual([handler for handler in root.handlers if handler not in before], [])

    def test_a_second_service_with_its_own_queue_gets_its_own_handler(self):
        first = APP.DownloaderService(APP.AppConfig(), APP.BoundedLogQueue())
        second_queue = APP.BoundedLogQueue()
        second = APP.DownloaderService(APP.AppConfig(), second_queue)
        first._install_logging()
        second._install_logging()
        queues = [h.target_queue for h in logging.getLogger().handlers if isinstance(h, APP.QueueLogHandler)]
        self.assertIn(second_queue, queues)


class LogDirTests(unittest.TestCase):
    def test_the_env_override_wins_over_appdata(self):
        with tempfile.TemporaryDirectory() as temp:
            override = Path(temp) / "logs-here"
            with mock.patch.dict(os.environ, {"APPDATA": str(Path(temp) / "appdata"), APP.LOG_DIR_ENV_VAR: str(override)}):
                self.assertEqual(APP.LOG_DIR_ENV_VAR, "NISHIZUMI_PAINTS_LOG_DIR")
                self.assertEqual(APP.default_log_dir(), override)
                self.assertEqual(APP.default_log_file_path(), override / APP.LOG_FILENAME)

    def test_without_the_override_appdata_is_used(self):
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch.dict(os.environ, {"APPDATA": temp, APP.LOG_DIR_ENV_VAR: ""}):
                self.assertEqual(APP.default_log_dir(), Path(temp) / "Nishizumi-Paints" / APP.LOG_DIRNAME)
            with mock.patch.dict(os.environ, {"APPDATA": temp}):
                os.environ.pop(APP.LOG_DIR_ENV_VAR, None)
                self.assertEqual(APP.default_log_dir(), Path(temp) / "Nishizumi-Paints" / APP.LOG_DIRNAME)


class GroupedReloadTests(unittest.TestCase):
    def _debouncer(self, *car_indices, grouped=True, max_wait=0.6):
        self.sdk = _ReloadSdk()
        self.session = _session(*car_indices)
        debouncer = APP.TextureReloadDebouncer(APP.IracingSdkReader(sdk=self.sdk), self.session, debounce_seconds=SETTLE)
        self.addCleanup(debouncer.flush, False)
        if grouped:
            debouncer.begin_grouped_slots(max_wait_seconds=max_wait)
        return debouncer

    def test_default_max_wait_is_eight_seconds(self):
        self.assertEqual(APP.TEXTURE_RELOAD_GROUPED_MAX_WAIT_SECONDS, 8.0)
        debouncer = APP.TextureReloadDebouncer(None, None)
        debouncer.begin_grouped_slots()
        self.assertEqual(debouncer._max_wait_seconds, 8.0)

    def test_car_helmet_and_suit_arriving_apart_give_one_reload(self):
        # A wide max wait keeps the test stable; the group closes on the suit, not on the deadline.
        debouncer = self._debouncer(5, max_wait=1.0)
        start = time.monotonic()
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR), _saved(self.session, 5, APP.PaintType.CAR_SPEC)])
        time.sleep(0.2)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.HELMET)])
        time.sleep(0.2)
        self.assertEqual(self.sdk.reloads, [])
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.SUIT)])
        time.sleep(SETTLE + 0.3)
        self.assertEqual(self.sdk.reloads, [5])
        # It fired on the settle after the suit, well before the max wait.
        self.assertLess(self.sdk.times[0] - start, 0.95)
        time.sleep(0.5)
        self.assertEqual(self.sdk.reloads, [5])

    def test_a_car_number_file_counts_as_the_car_paint(self):
        debouncer = self._debouncer(5, max_wait=5.0)
        debouncer.request_saved_items([
            _saved(self.session, 5, APP.PaintType.CAR_NUMBER),
            _saved(self.session, 5, APP.PaintType.HELMET),
            _saved(self.session, 5, APP.PaintType.SUIT),
        ])
        time.sleep(SETTLE + 0.3)
        self.assertEqual(self.sdk.reloads, [5])

    def test_a_spec_map_alone_does_not_complete_the_group(self):
        debouncer = self._debouncer(5, max_wait=0.6)
        debouncer.request_saved_items([
            _saved(self.session, 5, APP.PaintType.CAR_SPEC),
            _saved(self.session, 5, APP.PaintType.HELMET),
            _saved(self.session, 5, APP.PaintType.SUIT),
        ])
        time.sleep(SETTLE + 0.2)
        self.assertEqual(self.sdk.reloads, [])
        time.sleep(0.6)
        self.assertEqual(self.sdk.reloads, [5])

    def test_a_car_whose_helmet_never_arrives_reloads_once_at_the_max_wait(self):
        debouncer = self._debouncer(5, max_wait=0.6)
        start = time.monotonic()
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR)])
        time.sleep(0.2)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.SUIT)])
        time.sleep(0.2)
        self.assertEqual(self.sdk.reloads, [])
        time.sleep(0.6)
        self.assertEqual(self.sdk.reloads, [5])
        self.assertGreaterEqual(self.sdk.times[0] - start, 0.55)
        time.sleep(0.3)
        self.assertEqual(self.sdk.reloads, [5])

    def test_files_after_the_group_fired_start_a_new_group(self):
        debouncer = self._debouncer(5, max_wait=0.4)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR)])
        time.sleep(0.7)
        self.assertEqual(self.sdk.reloads, [5])
        # A late helmet opens a new group, so it waits for the rest (or the max wait) again.
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.HELMET)])
        time.sleep(SETTLE + 0.1)
        self.assertEqual(self.sdk.reloads, [5])
        time.sleep(0.5)
        self.assertEqual(self.sdk.reloads, [5, 5])

    def test_cars_are_grouped_separately(self):
        debouncer = self._debouncer(5, 6, max_wait=5.0)
        debouncer.request_saved_items([
            _saved(self.session, 5, APP.PaintType.CAR),
            _saved(self.session, 5, APP.PaintType.HELMET),
            _saved(self.session, 5, APP.PaintType.SUIT),
            _saved(self.session, 6, APP.PaintType.CAR),
        ])
        time.sleep(SETTLE + 0.3)
        self.assertEqual(self.sdk.reloads, [5])
        debouncer.flush(force=True)
        self.assertEqual(sorted(self.sdk.reloads), [5, 6])

    def test_flush_fires_every_pending_car_once_and_closes(self):
        debouncer = self._debouncer(5, 6, max_wait=60.0)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR), _saved(self.session, 6, APP.PaintType.HELMET)])
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.SUIT)])
        debouncer.flush(force=True)
        self.assertEqual(sorted(self.sdk.reloads), [5, 6])
        self.assertFalse(debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.HELMET)]))
        time.sleep(SETTLE + 0.2)
        self.assertEqual(sorted(self.sdk.reloads), [5, 6])
        self.assertEqual(debouncer._timers, {})
        self.assertEqual(debouncer._groups, {})

    def test_nothing_fires_after_a_flush_without_force(self):
        debouncer = self._debouncer(5, max_wait=0.3)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR)])
        debouncer.flush(force=False)
        time.sleep(0.5)
        self.assertEqual(self.sdk.reloads, [])


class UngroupedReloadTests(unittest.TestCase):
    def _debouncer(self, *car_indices):
        self.sdk = _ReloadSdk()
        self.session = _session(*car_indices)
        debouncer = APP.TextureReloadDebouncer(APP.IracingSdkReader(sdk=self.sdk), self.session, debounce_seconds=SETTLE)
        self.addCleanup(debouncer.flush, False)
        return debouncer

    def test_a_lone_car_paint_reloads_after_the_settle(self):
        debouncer = self._debouncer(5)
        start = time.monotonic()
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR)])
        time.sleep(SETTLE + 0.3)
        self.assertEqual(self.sdk.reloads, [5])
        self.assertLess(self.sdk.times[0] - start, 0.35)

    def test_files_further_apart_than_the_settle_reload_each_time(self):
        debouncer = self._debouncer(5)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.CAR)])
        time.sleep(SETTLE + 0.25)
        debouncer.request_saved_items([_saved(self.session, 5, APP.PaintType.HELMET)])
        time.sleep(SETTLE + 0.25)
        self.assertEqual(self.sdk.reloads, [5, 5])

    def test_files_close_together_reload_once(self):
        debouncer = self._debouncer(5)
        for paint_type in (APP.PaintType.CAR, APP.PaintType.HELMET, APP.PaintType.SUIT):
            debouncer.request_saved_items([_saved(self.session, 5, paint_type)])
            time.sleep(0.02)
        time.sleep(SETTLE + 0.3)
        self.assertEqual(self.sdk.reloads, [5])


class ReloadLogTests(unittest.TestCase):
    def test_one_summary_line_per_pass(self):
        sdk = _ReloadSdk()
        session = _session(5, 6)
        debouncer = APP.TextureReloadDebouncer(APP.IracingSdkReader(sdk=sdk), session, debounce_seconds=0.05)
        with self.assertLogs(level="DEBUG") as captured:
            debouncer.request_saved_items([_saved(session, 5, APP.PaintType.CAR)])
            time.sleep(0.4)
            debouncer.request_saved_items([_saved(session, 5, APP.PaintType.HELMET), _saved(session, 6, APP.PaintType.CAR)])
            debouncer.flush(force=True)
            debouncer.flush(force=True)
        self.assertEqual(len(sdk.reloads), 3)
        summaries = [r for r in captured.records if r.getMessage().startswith("Texture reloads this pass")]
        self.assertEqual([r.getMessage() for r in summaries], ["Texture reloads this pass: 2 car(s), 3 reload(s)."])
        self.assertEqual(summaries[0].levelno, logging.INFO)
        per_car = [r for r in captured.records if r.getMessage().startswith("Triggered iRacing texture reload via SDK for carIdx")]
        self.assertEqual(len(per_car), 3)
        self.assertTrue(all(r.levelno == logging.DEBUG for r in per_car))

    def test_no_summary_without_a_reload(self):
        sdk = _ReloadSdk()
        debouncer = APP.TextureReloadDebouncer(APP.IracingSdkReader(sdk=sdk), _session(5), debounce_seconds=0.05)
        with self.assertNoLogs(level="INFO"):
            debouncer.flush(force=True)

    def test_the_global_reload_line_stays_info(self):
        sdk = _ReloadSdk()
        with self.assertLogs(level="INFO") as captured:
            self.assertTrue(APP.trigger_texture_reload(APP.IracingSdkReader(sdk=sdk)))
        self.assertEqual(sdk.global_reloads, 1)
        self.assertIn("INFO:root:Triggered iRacing texture reload via SDK", captured.output)


if __name__ == "__main__":
    unittest.main()
