"""任务栏图标运行的程序：打开 AI 小屋；已经开着就把它叫到前面。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.core import app

app.main()
