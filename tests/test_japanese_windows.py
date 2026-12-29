"""日文界面的小窗口、布置页和图鉴，和英文走同一遍。单独一个文件，好和英文同时跑。"""
import unittest

from tests import test_english_windows
from tests.hut import chinese


class Japanese(test_english_windows.Windows):
    """日文也用汉字，所以认的是混进来的简体字。"""
    code, left = "ja", staticmethod(chinese)


if __name__ == "__main__":
    unittest.main()
