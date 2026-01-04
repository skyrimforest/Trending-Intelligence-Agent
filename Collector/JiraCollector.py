from trending.Collector.BaseCollector import BaseCollector
from typing import Dict, Any, Optional
import requests

class JinaCollector(BaseCollector):
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(name="JinaReader")
        self.headers = {}
        if api_key:
            self.headers["Authorization"] = f"Bearer {api_key}"

    def fetch(self, url: str) -> str:
        """调用 Jina API 获取网页内容"""
        jina_endpoint = f"https://r.jina.ai/{url}"
        response = requests.get(jina_endpoint, headers=self.headers, timeout=30)

        if response.status_code == 200:
            return response.text
        else:
            raise Exception(f"HTTP {response.status_code}: 无法通过 Jina 访问页面")

    def to_markdown(self, raw_data: str) -> str:
        """
        因为 Jina 默认返回的就是高质量 Markdown，
        这里可以直接返回，或者增加一些正则清洗。
        """
        # 如果需要过滤掉一些不必要的广告或页脚，可以在这里处理
        cleaned_content = raw_data.strip()
        return cleaned_content
