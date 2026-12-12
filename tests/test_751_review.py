import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "Nishizumi_Paintsv6_nobrowser.py"


def load_module():
    module_name = "nishizumi_751_review_under_test"
    if module_name in sys.modules:
        return sys.modules[module_name]
    spec = importlib.util.spec_from_file_location(module_name, MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class SessionLegendWrapTests(unittest.TestCase):
    def test_legend_wraps_into_rows_that_fit_960px(self):
        module = load_module()
        per_row = module.SESSION_STATUS_LEGEND_PER_ROW
        self.assertGreaterEqual(per_row, 1)
        self.assertLessEqual(per_row, 5)
        rows = [module.SESSION_STATUS_LEGEND[i:i + per_row] for i in range(0, len(module.SESSION_STATUS_LEGEND), per_row)]
        self.assertLessEqual(len(rows), 2)
        for row in rows:
            # Rough width budget: ~7 px per character plus 12 px padding per item.
            width = sum(len(text) * 7 + 12 for _code, text in row)
            self.assertLess(width, 900)


if __name__ == "__main__":
    unittest.main()
