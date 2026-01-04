import os
import json
import time
from pathlib import Path
from trending.Utils.helper import LOG_DIR

cwd = os.getcwd()


class PipelineLogger:
    def __init__(self, log_dir=LOG_DIR):
        # 创建以当前时间命名的文件夹
        self.run_id = time.strftime("%Y%m%d_%H%M%S")
        self.base_path = Path(log_dir) / self.run_id
        self.base_path.mkdir(parents=True, exist_ok=True)
        print(f"📁 日志系统已启动，本次运行数据保存在: {self.base_path}")

    def save_markdown(self, name: str, content: str):
        """保存抓取到的原始网页 Markdown"""
        file_path = self.base_path / f"{name}.md"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

    def save_json(self, name: str, data: dict):
        """保存 JSON 对象（如 LLM 返回的原始结果或元数据）"""
        file_path = self.base_path / f"{name}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_text(self, name: str, text: str):
        """保存 Prompt 或 错误日志"""
        file_path = self.base_path / f"{name}.txt"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text)
