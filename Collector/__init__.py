"""
Collector 模块 - 数据采集模块

导出主要的采集器类供外部使用
"""

from .BaseCollector import BaseCollector
from .JiraCollector import JiraCollector

__all__ = ["BaseCollector", "JiraCollector"]
