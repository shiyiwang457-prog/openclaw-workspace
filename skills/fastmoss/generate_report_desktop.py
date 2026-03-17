#!/usr/bin/env python3
"""
生成选品报告 - 桌面版
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from daily_workflow import DailyWorkflow
from report_generator import ReportGenerator

# 设置桌面选品文件夹为输出目录
OUTPUT_DIR = os.path.expanduser("~/Desktop/选品")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 修改 ReportGenerator 默认输出目录
original_init = ReportGenerator.__init__
def patched_init(self, output_dir=None):
    if not output_dir:
        output_dir = OUTPUT_DIR
    self.output_dir = output_dir
    os.makedirs(output_dir, exist_ok=True)

ReportGenerator.__init__ = patched_init

if __name__ == "__main__":
    print(f"🚀 开始生成选品报告...")
    print(f"📁 输出目录: {OUTPUT_DIR}")
    print()
    
    workflow = DailyWorkflow()
    results = workflow.run()
    
    print()
    print("✅ 报告生成完成！")
