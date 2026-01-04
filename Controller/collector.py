"""
采集控制器 - 负责协调各数据源的采集任务
"""

from typing import Dict, Any, List, Optional
from Collector.BaseCollector import BaseCollector
from Collector.JiraCollector import JiraCollector
import logging

logger = logging.getLogger(__name__)


class CollectorController:
    """
    采集任务的主控制器
    职责：
    - 管理多个采集器实例
    - 协调采集任务的执行
    - 收集和返回采集结果
    """

    def __init__(self):
        """初始化各种采集器"""
        self.collectors: Dict[str, BaseCollector] = {
            "jira": JiraCollector(),
            # 可添加更多采集器：GitHub、GitLab、RSS 等
        }

    def trigger_collection(self, source: str = "all") -> Dict[str, Any]:
        """
        触发数据采集任务

        Args:
            source: 数据源标识 ("all" 表示采集所有源)

        Returns:
            包含采集任务状态的字典
        """
        try:
            if source == "all":
                sources_to_collect = list(self.collectors.keys())
            else:
                sources_to_collect = [source]

            # 验证源是否存在
            invalid_sources = [s for s in sources_to_collect if s not in self.collectors]
            if invalid_sources:
                return {
                    "status": "error",
                    "message": f"Unknown data sources: {invalid_sources}",
                    "valid_sources": list(self.collectors.keys()),
                }

            # 执行采集
            results = {}
            for src in sources_to_collect:
                collector = self.collectors[src]
                # 这里可以调用 collector 的 collect 方法
                results[src] = {
                    "status": "collecting",
                    "collector": src,
                }

            logger.info(f"Collection started for sources: {sources_to_collect}")

            return {
                "status": "success",
                "message": f"Collection tasks triggered for: {sources_to_collect}",
                "tasks": results,
            }

        except Exception as e:
            logger.error(f"Collection trigger failed: {str(e)}")
            return {"status": "error", "message": str(e)}

    def get_collection_status(self, task_id: str) -> Dict[str, Any]:
        """
        获取采集任务的当前状态

        Args:
            task_id: 采集任务ID

        Returns:
            任务状态信息
        """
        # TODO: 实现任务状态查询
        return {
            "task_id": task_id,
            "status": "in_progress",
            "progress": 45,
            "collected_items": 234,
        }

    def list_available_sources(self) -> Dict[str, Any]:
        """
        列出所有可用的数据源

        Returns:
            可用数据源列表
        """
        return {
            "available_sources": list(self.collectors.keys()),
            "count": len(self.collectors),
        }

    def register_collector(self, name: str, collector: BaseCollector) -> Dict[str, Any]:
        """
        注册新的采集器

        Args:
            name: 采集器名称
            collector: 采集器实例

        Returns:
            注册结果
        """
        if name in self.collectors:
            return {"status": "error", "message": f"Collector '{name}' already exists"}

        self.collectors[name] = collector
        logger.info(f"Collector '{name}' registered successfully")
        return {"status": "success", "message": f"Collector '{name}' registered"}
