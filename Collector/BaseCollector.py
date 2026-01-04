import time
import requests
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseCollector(ABC):
    """
    数据采集器基类
    职责：输入 URL/资源路径，输出标准化的 Markdown 文本及其元数据。
    """

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def fetch(self, url: str) -> Any:
        """从 URL 获取原始数据（由子类实现具体协议，如 HTTP, File, FTP 等）"""
        pass

    @abstractmethod
    def to_markdown(self, raw_data: Any) -> str:
        """将原始数据转换为干净的 Markdown 格式"""
        pass

    def collect(self, url: str) -> Dict[str, Any]:
        """
        主工作流：执行采集任务并返回带元数据的标准包
        """
        start_time = time.time()
        status = "success"
        markdown_content = ""
        error_msg = ""

        try:
            # 1. 抓取原始数据
            raw_data = self.fetch(url)
            # 2. 转换为 Markdown
            markdown_content = self.to_markdown(raw_data)
        except Exception as e:
            status = "failed"
            error_msg = str(e)

        end_time = time.time()

        # 返回标准字典结构，方便 Extractor 直接调用
        return {
            "collector_name": self.name,
            "status": status,
            "source_url": url,
            "content": markdown_content,  # 这里的 content 是传给 Extractor 的核心
            "error": error_msg,
            "metadata": {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "latency_ms": int((end_time - start_time) * 1000),
            },
        }
