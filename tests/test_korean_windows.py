"""韩文界面的小窗口、布置页和图鉴，和英文走同一遍。"""
import unittest

from tests import test_english_windows


class Korean(test_english_windows.Windows):
    code = "ko"


if __name__ == "__main__":
    unittest.main()
