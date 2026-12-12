import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "Nishizumi_Paintsv6_nobrowser.py"
SPEC = importlib.util.spec_from_file_location("nishizumi_paints_751_ui_test_module", MODULE_PATH)
APP = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = APP
SPEC.loader.exec_module(APP)


class CareerPaintSourceChoiceTests(unittest.TestCase):
    def test_the_four_choices_cover_every_paint_source_in_order(self):
        self.assertEqual(
            [value for value, _label in APP.CAREER_AI_PAINT_SOURCE_CHOICES],
            ["off", "random", "collections_then_random", "collections"],
        )
        self.assertEqual(
            {value for value, _label in APP.CAREER_AI_PAINT_SOURCE_CHOICES}, set(APP.CAREER_AI_PAINT_SOURCES)
        )
        labels = dict(APP.CAREER_AI_PAINT_SOURCE_CHOICES)
        self.assertEqual(labels["random"], "Random paints only")
        self.assertEqual(labels["collections_then_random"], "My collections first, random paints for the rest")
        self.assertEqual(labels["collections"], "Only my collections")

    def test_every_radio_value_survives_normalization(self):
        for value, _label in APP.CAREER_AI_PAINT_SOURCE_CHOICES:
            self.assertEqual(APP.normalize_career_ai_paint_source(value), value)

    def test_which_choices_use_collections_and_random_paints(self):
        self.assertEqual(
            [APP.career_ai_paint_source_uses_collections(v) for v, _ in APP.CAREER_AI_PAINT_SOURCE_CHOICES],
            [False, False, True, True],
        )
        self.assertEqual(
            [APP.career_ai_paint_source_uses_random(v) for v, _ in APP.CAREER_AI_PAINT_SOURCE_CHOICES],
            [False, True, True, False],
        )

    def test_summary_names_the_random_source_and_the_collection_count(self):
        self.assertIn("default paints", APP.career_ai_paint_source_summary("off", 3, "online"))
        self.assertIn("Trading Paints showroom", APP.career_ai_paint_source_summary("random", 0, "online"))
        self.assertIn("local random pool", APP.career_ai_paint_source_summary("random", 0, "local"))
        self.assertIn("2 career collections first", APP.career_ai_paint_source_summary("collections_then_random", 2, "online"))
        self.assertIn("only from 1 career collection", APP.career_ai_paint_source_summary("collections", 1, "online"))
        self.assertIn("No career collections listed", APP.career_ai_paint_source_summary("collections", 0, "online"))


class CollectionPoolLeftoverChoiceTests(unittest.TestCase):
    def test_each_radio_value_maps_to_flags_and_back(self):
        expected = {
            "collections_then_random": (True, False),
            "collections_only_repeat": (False, True),
            "collections_only": (False, False),
        }
        self.assertEqual([mode for mode, _label in APP.TP_COLLECTION_POOL_LEFTOVER_CHOICES], list(APP.TP_COLLECTION_POOL_MODES))
        for mode, flags in expected.items():
            self.assertEqual(APP.tp_collection_pool_flags_for_mode(mode), flags)
            self.assertEqual(APP.tp_collection_pool_mode_from_flags(*flags), mode)

    def test_showroom_allowed_ignores_the_repeat_flag(self):
        self.assertEqual(APP.tp_collection_pool_mode_from_flags(True, True), "collections_then_random")

    def test_summary_is_mode_aware_and_says_when_the_pool_is_unused(self):
        self.assertIn("only when Step 2 is Online", APP.tp_collection_pool_summary_text(["123"], "collections_only", "local"))
        self.assertIn("No collections listed", APP.tp_collection_pool_summary_text([], "collections_only", "online"))
        self.assertIn("random showroom paint", APP.tp_collection_pool_summary_text(["1"], "collections_then_random", "online"))
        self.assertIn("reused", APP.tp_collection_pool_summary_text(["1"], "collections_only_repeat", "online"))
        self.assertIn("keep their current paint", APP.tp_collection_pool_summary_text(["1"], "collections_only", "online"))

    def test_easy_summary_line(self):
        self.assertEqual(
            APP.easy_random_source_summary("online", 2, "collections_then_random"),
            "Source: Online (Trading Paints showroom) • Collections: 2, then random paints • change in Advanced → Random",
        )
        self.assertIn("Local (your local random pool)", APP.easy_random_source_summary("local", 0, "collections_only"))
        self.assertIn("not used with Local", APP.easy_random_source_summary("local", 3, "collections_only"))
        self.assertIn("Collections: none", APP.easy_random_source_summary("online", 0, "collections_only"))


class ReleaseHighlightsTests(unittest.TestCase):
    def test_bullets_under_a_highlights_heading(self):
        body = (
            "Intro paragraph.\n\n- not this one\n\n## Highlights\n\nSome words.\n\n"
            "- **Career** mode AI\n* Second [item](https://example.com)\n\n### Fixes\n- a fix\n"
        )
        self.assertEqual(APP.parse_release_highlights(body), ("Career mode AI", "Second item"))

    def test_a_whats_new_heading_of_any_level(self):
        body = "# 7.5.1\n\n#### What’s new\n- one\n- two\n## Checksums\n- three\n"
        self.assertEqual(APP.parse_release_highlights(body), ("one", "two"))
        body = "## What's new in 7.5.1\r\n- `code` and _italic_ and __bold__\r\n"
        self.assertEqual(APP.parse_release_highlights(body), ("code and italic and bold",))

    def test_without_a_heading_the_first_list_is_used(self):
        body = "Thanks!\n\n- first\n- second\n  continued\n\nOther text\n\n- later list\n"
        self.assertEqual(APP.parse_release_highlights(body), ("first", "second continued"))

    def test_no_usable_list_gives_nothing(self):
        self.assertEqual(APP.parse_release_highlights(""), ())
        self.assertEqual(APP.parse_release_highlights(None), ())
        self.assertEqual(APP.parse_release_highlights("Just a paragraph.\n\nAnd another."), ())
        self.assertEqual(APP.parse_release_highlights("## Highlights\n\nNo bullets here.\n"), ())

    def test_markdown_is_stripped_and_checksums_are_skipped(self):
        body = (
            "## Highlights\n- See <https://x.test/a> and ![img](a.png) <b>bold</b> ~~old~~ snake_case_name\n"
            f"- {'a' * 64}  NishizumiPaints-Setup-7.5.1.exe\n- [x] done &amp; dusted\n"
        )
        self.assertEqual(
            APP.parse_release_highlights(body),
            ("See https://x.test/a and img bold old snake_case_name", "done & dusted"),
        )

    def test_limits(self):
        long_item = "word " * 60
        body = "## Highlights\n" + "".join(f"- item {index} {long_item}\n" for index in range(10))
        items = APP.parse_release_highlights(body)
        self.assertLessEqual(len(items), 6)
        self.assertLessEqual(sum(len(item) for item in items), 600)
        for item in items:
            self.assertLessEqual(len(item), APP.RELEASE_HIGHLIGHT_ITEM_MAX_CHARS)
            self.assertTrue(item.endswith("…"))
        self.assertEqual(len(APP.parse_release_highlights("- a\n- b\n- c\n", max_items=2)), 2)
        self.assertEqual(APP.parse_release_highlights("- abc\n- def\n", max_chars=4), ("abc",))

    def test_extract_release_info_fills_highlights_and_still_reads_the_digest(self):
        digest = "c" * 64
        asset = "NishizumiPaints-Setup-7.5.1.exe"
        body = f"## Highlights\n- Career Mode AI choices\n- Short changelog\n\n## Checksums\n\n```\n{digest}  {asset}\n```\n"
        info = APP._extract_release_info(
            {
                "tag_name": "v7.5.1",
                "html_url": "https://github.com/x/y/releases/tag/v7.5.1",
                "body": body,
                "assets": [
                    {
                        "name": asset,
                        "browser_download_url": f"https://github.com/x/y/releases/download/v7.5.1/{asset}",
                        "size": 10,
                    }
                ],
            }
        )
        self.assertEqual(info.asset_sha256, digest)
        self.assertEqual(info.highlights, ("Career Mode AI choices", "Short changelog"))

    def test_extract_release_info_without_a_body(self):
        info = APP._extract_release_info({"tag_name": "v7.5.1", "html_url": ""})
        self.assertEqual(info.highlights, ())
        info = APP._extract_release_info({"tag_name": "v7.5.1", "body": None})
        self.assertEqual(info.highlights, ())

    def test_update_prompt_lines(self):
        release = APP.GitHubReleaseInfo(tag_name="v7.5.1", html_url="", highlights=("One", "Two"))
        self.assertEqual(APP.update_prompt_highlight_lines(release), ["What's new:", "• One", "• Two", ""])
        self.assertEqual(APP.update_prompt_highlight_lines(APP.GitHubReleaseInfo(tag_name="v7.5.1", html_url="")), [])

    def test_prompt_for_update_shows_the_highlights_between_versions_and_question(self):
        ui = mock.MagicMock()
        ui.messagebox.askyesno.return_value = False
        release = APP.GitHubReleaseInfo(tag_name="v9.0.0", html_url="", highlights=("Career Mode AI choices",))
        APP.DownloaderUI._prompt_for_update(ui, release)
        message = ui.messagebox.askyesno.call_args[0][1]
        self.assertIn("Latest release: v9.0.0\n\nWhat's new:\n• Career Mode AI choices\n\nOpen the GitHub release page now?", message)


class WhatsNewTests(unittest.TestCase):
    NOTES = {"7.5.1": ("a", "b"), "7.6.0": ("c",), "7.4.0": ("old",), "8.0.0": ("future",)}

    def test_there_are_notes_for_this_version(self):
        self.assertIn(APP.APP_VERSION, APP.WHATS_NEW)
        lines = APP.WHATS_NEW[APP.APP_VERSION]
        self.assertTrue(4 <= len(lines) <= 6)
        for line in lines:
            self.assertLessEqual(len(line), 140)

    def test_an_update_shows_every_newer_version_newest_first(self):
        versions, record = APP.whats_new_startup_plan("7.6.0", "7.5.0", notes=self.NOTES)
        self.assertEqual(versions, ["7.6.0", "7.5.1"])
        self.assertTrue(record)
        self.assertEqual(
            APP.whats_new_bullets(versions, self.NOTES), [("7.6.0", "c"), ("7.5.1", "a"), ("7.5.1", "b")]
        )
        self.assertEqual(len(APP.whats_new_bullets(versions, self.NOTES, max_items=2)), 2)

    def test_fresh_install_records_silently(self):
        self.assertEqual(APP.whats_new_startup_plan("7.5.1", "", notes=self.NOTES), ([], True))
        self.assertEqual(APP.whats_new_startup_plan("7.5.1", "7.5.0", fresh_install=True, notes=self.NOTES), ([], True))

    def test_same_or_older_build_shows_nothing_and_keeps_the_seen_version(self):
        self.assertEqual(APP.whats_new_startup_plan("7.5.1", "7.5.1", notes=self.NOTES), ([], False))
        self.assertEqual(APP.whats_new_startup_plan("7.5.0", "7.5.1", notes=self.NOTES), ([], False))

    def test_update_without_notes_is_recorded(self):
        self.assertEqual(APP.whats_new_startup_plan("7.5.2", "7.5.1", notes=self.NOTES), ([], True))

    def test_release_page_url(self):
        self.assertTrue(APP.github_release_page_url("7.5.1").endswith("/releases/tag/v7.5.1"))
        self.assertTrue(APP.github_release_page_url("v7.5.1").endswith("/releases/tag/v7.5.1"))


class LastSeenVersionConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="np751_cfg_")
        self.addCleanup(shutil.rmtree, self.temp_dir, True)
        self.store = APP.ConfigStore.__new__(APP.ConfigStore)
        self.store.path = Path(self.temp_dir) / "settings.json"

    def test_no_settings_file_means_fresh_install(self):
        self.assertEqual(self.store.load().last_seen_version, "")

    def test_settings_from_750_or_older_count_as_750(self):
        self.store.path.write_text(json.dumps({"quick_start_completed": True, "ui_mode": "easy"}), encoding="utf-8")
        self.assertEqual(self.store.load().last_seen_version, "7.5.0")

    def test_the_seen_version_round_trips(self):
        config = APP.AppConfig(last_seen_version="7.5.1")
        self.store.save(config)
        self.assertEqual(self.store.load().last_seen_version, "7.5.1")
        self.store.save_last_seen_version("7.6.0")
        loaded = self.store.load()
        self.assertEqual(loaded.last_seen_version, "7.6.0")

    def test_saving_the_seen_version_keeps_other_settings(self):
        self.store.save(APP.AppConfig(poll_seconds=2.5))
        self.store.save_last_seen_version("7.5.1")
        self.assertEqual(self.store.load().poll_seconds, 2.5)


class QuickStartSafeLanesTests(unittest.TestCase):
    def test_first_run_forces_safe_lanes_for_easy_only(self):
        self.assertTrue(APP.quick_start_forces_safe_lanes("easy", "easy", rerun=False))
        self.assertFalse(APP.quick_start_forces_safe_lanes("advanced", "easy", rerun=False))

    def test_rerun_only_when_switching_from_advanced_to_easy(self):
        self.assertTrue(APP.quick_start_forces_safe_lanes("easy", "advanced", rerun=True))
        self.assertFalse(APP.quick_start_forces_safe_lanes("easy", "easy", rerun=True))
        self.assertFalse(APP.quick_start_forces_safe_lanes("advanced", "advanced", rerun=True))
        self.assertFalse(APP.quick_start_forces_safe_lanes("advanced", "easy", rerun=True))


class _FakeTrayIcon:
    def __init__(self, *_args, **_kwargs):
        pass

    def start(self):
        pass

    def stop(self):
        pass

    def show(self, *_args, **_kwargs):
        return False

    def hide(self):
        pass


class _FakeSignalServer:
    def __init__(self, *_args, **_kwargs):
        pass

    def start(self):
        pass

    def stop(self):
        pass


def build_test_ui(appdata: Path, config: "APP.AppConfig | None" = None, raw_settings: dict | None = None):
    """Build the real DownloaderUI against a throwaway APPDATA, with no service, tray,
    network, registry or real iRacing folder. Returns (ui, ExitStack); close the stack
    after destroying the window."""
    stack = ExitStack()
    # Only this one variable changes: patch.dict would empty the whole environment for a
    # moment on exit, and a background thread reading APPDATA then would use the real one.
    previous_appdata = os.environ.get("APPDATA")
    os.environ["APPDATA"] = str(appdata)

    def _restore_appdata():
        if previous_appdata is None:
            os.environ.pop("APPDATA", None)
        else:
            os.environ["APPDATA"] = previous_appdata

    stack.callback(_restore_appdata)
    docs = appdata / "Documents" / "iRacing"
    (docs / "paint").mkdir(parents=True, exist_ok=True)
    stack.enter_context(mock.patch.object(APP, "auto_detect_iracing_documents_dir", lambda *_a, **_k: docs))
    stack.enter_context(mock.patch.object(APP, "_IRACING_DOCUMENTS_DIR_CACHE", None))
    stack.enter_context(mock.patch.object(APP, "setup_logging", lambda *_a, **_k: None))
    stack.enter_context(mock.patch.object(APP, "WindowsTrayIcon", _FakeTrayIcon))
    stack.enter_context(mock.patch.object(APP, "SingleInstanceSignalServer", _FakeSignalServer))
    stack.enter_context(mock.patch.object(APP.DownloaderService, "start", lambda self: None))
    stack.enter_context(mock.patch.object(APP, "webbrowser"))
    for name in (
        "_apply_autostart",
        "_hide_console_window",
        "_schedule_update_check",
        "_start_trading_paints_check",
        "_start_tp_showroom_mapping_startup_scan",
        "_poll_service",
        "_refresh_iracing_sdk_memory_status",
    ):
        stack.enter_context(mock.patch.object(APP.DownloaderUI, name, lambda self, *_a, **_k: None))
    stack.enter_context(mock.patch.object(APP.DownloaderUI, "_attach_to_existing_headless_if_available", lambda self: False))
    store_path = appdata / APP.APP_CONFIG_DIRNAME / "settings.json"
    store_path.parent.mkdir(parents=True, exist_ok=True)
    if raw_settings is not None:
        store_path.write_text(json.dumps(raw_settings), encoding="utf-8")
    elif config is not None:
        store = APP.ConfigStore()
        store.save(config)
    try:
        # The startup timers for Quick Start and What's new would fire at random points
        # of a test; the tests call them directly instead.
        with mock.patch.object(APP.DownloaderUI, "show_quick_start_if_needed", lambda self: None), \
                mock.patch.object(APP.DownloaderUI, "show_whats_new_if_needed", lambda self: None):
            ui = APP.DownloaderUI(launched_from_autostart=False)
    except Exception:
        stack.close()
        raise
    ui.messagebox = mock.MagicMock()
    ui.messagebox.askyesno.return_value = True
    return ui, stack


def _all_widgets(widget):
    yield widget
    for child in widget.winfo_children():
        yield from _all_widgets(child)


def _radios_for(root, variable):
    name = str(variable)
    return [w for w in _all_widgets(root) if w.winfo_class() == "TRadiobutton" and str(w.cget("variable")) == name]


class UiSmokeTests(unittest.TestCase):
    """Build the real window with a redirected APPDATA (skipped without a display)."""

    def setUp(self):
        try:
            import tkinter
        except ImportError as exc:  # pragma: no cover
            raise unittest.SkipTest(f"tkinter is not available: {exc}")
        self.tkinter = tkinter
        self.appdata = Path(tempfile.mkdtemp(prefix="np751_ui_"))
        self.ui = None
        self.stack = None

    def tearDown(self):
        if self.ui is not None:
            try:
                self.ui._exiting = True
                self.ui.root.destroy()
            except Exception:
                pass
        if self.stack is not None:
            self.stack.close()
        self.ui = None
        shutil.rmtree(self.appdata, ignore_errors=True)

    def _build(self, **kwargs):
        config = kwargs.pop("config", None)
        if config is None and "raw_settings" not in kwargs:
            config = APP.AppConfig(quick_start_completed=True, last_seen_version=APP.APP_VERSION, auto_start=False)
        try:
            self.ui, self.stack = build_test_ui(self.appdata, config=config, **kwargs)
        except self.tkinter.TclError as exc:  # pragma: no cover - depends on the display
            raise unittest.SkipTest(f"no display available for Tk: {exc}")
        self._settle()
        return self.ui

    def _settle(self, rounds=4):
        for _ in range(rounds):
            self.ui.root.update()

    def test_career_choice_exists_in_random_tab_and_easy_screen_and_saves(self):
        ui = self._build()
        random_radios = _radios_for(ui.random_career_frame, ui.career_ai_paint_source_var)
        easy_radios = _radios_for(ui.easy_career_frame, ui.career_ai_paint_source_var)
        self.assertEqual(len(random_radios), 4)
        self.assertEqual(len(easy_radios), 4)
        self.assertEqual([str(r.cget("value")) for r in random_radios], [v for v, _ in APP.CAREER_AI_PAINT_SOURCE_CHOICES])

        ui.career_ai_paint_source_var.set("collections")
        ui.career_ai_helmets_var.set(False)
        ui.tp_collection_pool_leftover_var.set("collections_only_repeat")
        config = ui._read_ui_config()
        self.assertEqual(config.career_ai_paint_source, "collections")
        self.assertTrue(config.random_fallback_career_ai)
        self.assertFalse(config.career_ai_helmets)
        self.assertFalse(config.tp_collection_pool_allow_showroom_fallback)
        self.assertTrue(config.tp_collection_pool_repeat_when_strict)

        ui.career_ai_paint_source_var.set("off")
        ui.on_setting_changed()
        saved = APP.ConfigStore().load()
        self.assertEqual(saved.career_ai_paint_source, "off")
        self.assertFalse(saved.random_fallback_career_ai)
        self.assertFalse(ui.random_career_ai_var.get())
        self.assertFalse(saved.career_ai_helmets)
        self.assertEqual(saved.last_seen_version, APP.APP_VERSION)

    def test_derived_radios_are_rederived_from_the_saved_settings(self):
        ui = self._build()
        ui.tp_collection_pool_leftover_var.set("collections_only")
        ui.on_tp_collection_pool_leftover_changed()
        self.assertFalse(ui.tp_collection_pool_allow_showroom_var.get())
        self.assertFalse(ui.tp_collection_pool_repeat_var.get())
        # The radios are set again from what was saved, whatever else changed.
        ui.career_ai_paint_source_var.set("collections_then_random")
        ui.tp_collection_pool_leftover_var.set("collections_only_repeat")
        ui.config.tp_collection_pool_allow_showroom_fallback = True
        ui.on_setting_changed()
        self.assertEqual(ui.config.career_ai_paint_source, "collections_then_random")
        self.assertEqual(ui.career_ai_paint_source_var.get(), "collections_then_random")
        self.assertEqual(ui.tp_collection_pool_leftover_var.get(), "collections_only_repeat")
        self.assertTrue(ui.tp_collection_pool_repeat_var.get())
        ui.config.career_ai_paint_source = "random"
        ui.config.tp_collection_pool_allow_showroom_fallback = True
        ui.config.tp_collection_pool_repeat_when_strict = False
        ui._sync_derived_vars_from_config()
        self.assertEqual(ui.career_ai_paint_source_var.get(), "random")
        self.assertEqual(ui.tp_collection_pool_leftover_var.get(), "collections_then_random")

    def test_a_migrated_750_config_survives_the_first_gui_save(self):
        raw = {
            "quick_start_completed": True,
            "auto_start": False,
            "random_fallback_career_ai": True,
            "tp_fallback_mode": "online",
            "tp_collection_pool_sources": "111 222",
            "tp_collection_pool_allow_showroom_fallback": False,
            "tp_collection_pool_repeat_when_strict": True,
            "random_helmets_ai": False,
            "random_suits_ai": True,
            "random_accessory_defaults_migrated": True,
        }
        ui = self._build(raw_settings=raw)
        migrated = ui.config
        self.assertEqual(migrated.career_ai_paint_source, "collections")
        config = ui._read_ui_config()
        for field_name in (
            "career_ai_paint_source",
            "career_ai_collection_sources",
            "career_ai_collection_repeat",
            "career_ai_helmets",
            "career_ai_suits",
            "career_ai_keep_random_liveries",
            "tp_collection_pool_sources",
            "tp_collection_pool_allow_showroom_fallback",
            "tp_collection_pool_repeat_when_strict",
            "last_seen_version",
        ):
            self.assertEqual(getattr(config, field_name), getattr(migrated, field_name), field_name)
        self.assertEqual(APP.parse_tp_collection_ids_from_text(config.career_ai_collection_sources), ["111", "222"])
        self.assertTrue(config.career_ai_collection_repeat)
        self.assertFalse(config.career_ai_helmets)
        self.assertEqual(config.last_seen_version, "7.5.0")

    def test_local_mode_greys_out_the_online_only_controls(self):
        ui = self._build()
        ui.tp_fallback_mode_var.set("Local")
        ui._update_tp_fallback_ui(force=True)
        self.assertIn("Career collections still work in Local", ui.random_local_mode_note_var.get())
        self.assertTrue(ui.tp_showroom_source_checkbuttons[APP.TP_SHOWROOM_SOURCE_ORDER[0]].instate(["disabled"]))
        self.assertEqual(str(ui.tp_collection_pool_listbox.cget("state")), "disabled")
        ui.tp_collection_pool_sources_var.set("555")
        ui._sync_tp_collection_pool_listbox_from_var()
        self.assertEqual(ui.tp_collection_pool_listbox.get(0, "end"), ("555",))
        ui.tp_fallback_mode_var.set("Online")
        ui._update_tp_fallback_ui(force=True)
        self.assertEqual(ui.random_local_mode_note_var.get(), "")
        self.assertEqual(str(ui.tp_collection_pool_listbox.cget("state")), "normal")

    def test_step_two_stays_visible_when_only_career_ai_get_random_paints(self):
        ui = self._build()
        ui.main_notebook.select(ui.random_tab)
        for var in (
            ui.random_real_var, ui.random_ai_var, ui.random_helmets_real_var,
            ui.random_helmets_ai_var, ui.random_suits_real_var, ui.random_suits_ai_var,
        ):
            var.set(False)
        ui.career_ai_paint_source_var.set("random")
        ui._update_tp_fallback_ui(force=True)
        self._settle()
        self.assertTrue(ui.source_pref_frame.winfo_ismapped())
        ui.career_ai_paint_source_var.set("off")
        ui._update_tp_fallback_ui(force=True)
        self._settle()
        self.assertFalse(ui.source_pref_frame.winfo_ismapped())

    def test_career_collection_entry_follows_the_choice(self):
        ui = self._build()
        ui.career_ai_paint_source_var.set("random")
        ui._refresh_career_ai_controls()
        entries = [w for w in ui._career_ai_collection_widgets if w.winfo_class() == "TEntry"]
        self.assertTrue(entries)
        self.assertTrue(all(w.instate(["disabled"]) for w in entries))
        ui.career_ai_paint_source_var.set("collections_then_random")
        ui._refresh_career_ai_controls()
        self.assertTrue(all(not w.instate(["disabled"]) for w in entries))

    def test_wizard_rerun_walks_to_the_career_page(self):
        ui = self._build()
        ui.open_quick_start_wizard(force=True)
        self._settle()
        wizard = ui._quick_start_window
        self.assertIsNotNone(wizard)
        next_button = next(w for w in _all_widgets(wizard) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Next →")
        career_title = next(
            w for w in _all_widgets(wizard) if w.winfo_class() == "TLabel" and str(w.cget("text")) == "Career Mode AI"
        )
        career_page = career_title.master
        for _ in range(10):
            if self._page_on_top(wizard, career_page):
                break
            next_button.invoke()
            self._settle(2)
        self.assertTrue(self._page_on_top(wizard, career_page))
        self.assertEqual(len(_radios_for(career_page, ui.career_ai_paint_source_var)), 4)
        self.assertTrue(any(str(w.cget("text")) == "Skip the rest" for w in _all_widgets(wizard) if w.winfo_class() == "TButton"))
        skip = next(w for w in _all_widgets(wizard) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Skip the rest")
        skip.invoke()
        self._settle(2)
        self.assertIsNone(ui._quick_start_window)
        self.assertFalse(ui._quick_start_open)

    @staticmethod
    def _page_on_top(_wizard, page):
        # Pages share one grid cell; "winfo children" lists them in stacking order,
        # so the page shown is the last one.
        stacking = page.master.tk.splitlist(page.master.tk.call("winfo", "children", str(page.master)))
        return bool(stacking) and str(stacking[-1]) == str(page)

    def test_rerun_keeps_the_current_mode_and_lanes(self):
        config = APP.AppConfig(
            quick_start_completed=True, last_seen_version=APP.APP_VERSION, auto_start=False,
            ui_mode="advanced", tp_fallback_lanes_mode="session_total",
        )
        ui = self._build(config=config)
        ui.open_quick_start_wizard(force=True)
        self._settle()
        wizard = ui._quick_start_window
        advanced_radio = next(
            w for w in _all_widgets(wizard)
            if w.winfo_class() == "TRadiobutton" and str(w.cget("text")) == "Advanced mode"
        )
        mode_var_name = str(advanced_radio.cget("variable"))
        self.assertEqual(ui.root.getvar(mode_var_name), "advanced")
        skip = next(w for w in _all_widgets(wizard) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Skip the rest")
        skip.invoke()
        self._settle(2)
        self.assertEqual(ui.config.ui_mode, "advanced")
        self.assertEqual(ui.config.tp_fallback_lanes_mode, "session_total")

        # An Easy user who re-runs it keeps their lanes too.
        ui.ui_mode_var.set("easy")
        ui.tp_fallback_lanes_mode_var.set("Session Total")
        ui.on_setting_changed()
        ui.open_quick_start_wizard(force=True)
        self._settle()
        wizard = ui._quick_start_window
        easy_radio = next(
            w for w in _all_widgets(wizard)
            if w.winfo_class() == "TRadiobutton" and str(w.cget("text")) == "Easy mode (recommended)"
        )
        self.assertEqual(ui.root.getvar(str(easy_radio.cget("variable"))), "easy")
        next(w for w in _all_widgets(wizard) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Skip the rest").invoke()
        self._settle(2)
        self.assertEqual(ui.config.tp_fallback_lanes_mode, "session_total")

        # Switching from Advanced to Easy on the page still picks Safe lanes.
        ui.ui_mode_var.set("advanced")
        ui.on_setting_changed()
        ui.open_quick_start_wizard(force=True)
        self._settle()
        wizard = ui._quick_start_window
        easy_radio = next(
            w for w in _all_widgets(wizard)
            if w.winfo_class() == "TRadiobutton" and str(w.cget("text")) == "Easy mode (recommended)"
        )
        easy_radio.invoke()
        next(w for w in _all_widgets(wizard) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Skip the rest").invoke()
        self._settle(2)
        self.assertEqual(ui.config.ui_mode, "easy")
        self.assertEqual(ui.config.tp_fallback_lanes_mode, "safe")

    def test_first_run_wizard_starts_in_easy_and_picks_safe_lanes(self):
        config = APP.AppConfig(quick_start_completed=False, auto_start=False, ui_mode="advanced", tp_fallback_lanes_mode="session_total")
        ui = self._build(config=config)
        ui.show_quick_start_if_needed()
        self._settle()
        wizard = ui._quick_start_window
        easy_radio = next(
            w for w in _all_widgets(wizard)
            if w.winfo_class() == "TRadiobutton" and str(w.cget("text")) == "Easy mode (recommended)"
        )
        self.assertEqual(ui.root.getvar(str(easy_radio.cget("variable"))), "easy")
        next(w for w in _all_widgets(wizard) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Skip the rest").invoke()
        self._settle(2)
        self.assertTrue(ui.config.quick_start_completed)
        self.assertEqual(ui.config.ui_mode, "easy")
        self.assertEqual(ui.config.tp_fallback_lanes_mode, "safe")

    def test_whats_new_shows_once_after_an_update(self):
        raw = {"quick_start_completed": True, "auto_start": False}
        ui = self._build(raw_settings=raw)
        self.assertEqual(ui.config.last_seen_version, "7.5.0")
        ui.show_whats_new_if_needed()
        self._settle()
        dialog = ui._whats_new_window
        self.assertIsNotNone(dialog)
        self.assertEqual(dialog.title(), f"What's new in Nishizumi Paints {APP.APP_VERSION}")
        button_texts = [str(w.cget("text")) for w in _all_widgets(dialog) if w.winfo_class() == "TButton"]
        self.assertEqual(button_texts, ["Open Career settings", "Full release notes", "OK"])
        self.assertEqual(APP.ConfigStore().load().last_seen_version, APP.APP_VERSION)
        next(w for w in _all_widgets(dialog) if w.winfo_class() == "TButton" and str(w.cget("text")) == "Open Career settings").invoke()
        self._settle()
        self.assertIsNone(ui._whats_new_window)
        self.assertEqual(str(ui.main_notebook.select()), str(ui.random_tab))
        # A second start does not show it again.
        ui.show_whats_new_if_needed()
        self.assertIsNone(ui._whats_new_window)

    def test_whats_new_waits_for_a_minimized_window(self):
        raw = {"quick_start_completed": True, "auto_start": False, "last_seen_version": "7.5.0"}
        ui = self._build(raw_settings=raw)
        ui.root.withdraw()
        self._settle()
        ui.show_whats_new_if_needed()
        self.assertIsNone(ui._whats_new_window)
        self.assertTrue(ui._whats_new_pending)
        self.assertEqual(APP.ConfigStore().load().last_seen_version, "7.5.0")
        ui.root.deiconify()
        ui.show_whats_new_if_needed()
        self._settle()
        self.assertIsNotNone(ui._whats_new_window)
        self.assertFalse(ui._whats_new_pending)

    def test_fresh_install_never_shows_whats_new(self):
        ui = self._build(config=None, raw_settings={"auto_start": False, "launch_mode_preference": "gui"})
        self.assertFalse(ui.config.quick_start_completed)
        ui._quick_start_open = True  # Quick Start is on screen for a fresh install.
        ui.show_whats_new_if_needed()
        self.assertIsNone(ui._whats_new_window)
        self.assertEqual(APP.ConfigStore().load().last_seen_version, APP.APP_VERSION)


if __name__ == "__main__":
    unittest.main()
