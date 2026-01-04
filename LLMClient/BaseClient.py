from abc import ABC, abstractmethod
from typing import Optional, Generator, List, Dict


class BaseLLMClient(ABC):
    """
    LLM 客户端基类
    定义所有 LLM 服务的通用接口
    """
    
    def __init__(self, model: str, system_prompt: str = "你是一个有用的AI助手"):
        """
        初始化 LLM 客户端
        :param model: 模型名称
        :param system_prompt: 默认的系统提示词（用于多轮对话初始化）
        """
        self.model = model
        self.system_prompt_content = system_prompt
        self.history: List[Dict] = [{"role": "system", "content": system_prompt}]

    # ----------------------
    # 场景一：简单一次性对话 (Stateless)
    # ----------------------
    @abstractmethod
    def ask(self, user_prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.9, json_mode: bool = False) -> Optional[str]:
        """
        发送一次性请求（不保存历史上下文）
        :param user_prompt: 用户的问题或指令
        :param system_prompt: 可选的系统提示词
        :param temperature: 温度参数，控制输出的随机性
        :param json_mode: 是否启用 JSON 模式
        :return: LLM 的回复
        """
        pass

    # ----------------------
    # 场景二：流式响应 (Stateless & Streaming)
    # ----------------------
    @abstractmethod
    def ask_stream(self, user_prompt: str, system_prompt: Optional[str] = None) -> Generator[str, None, None]:
        """
        流式发送请求，返回生成器
        :param user_prompt: 用户的问题或指令
        :param system_prompt: 可选的系统提示词
        :return: 生成器，逐个产生响应文本块
        """
        pass

    # ----------------------
    # 场景三：多轮对话 (Stateful)
    # ----------------------
    @abstractmethod
    def chat(self, user_input: str) -> str:
        """
        多轮对话模式，会自动记录上下文
        :param user_input: 用户输入
        :return: AI 的回复
        """
        pass

    # ----------------------
    # 历史管理
    # ----------------------
    def clear_history(self) -> None:
        """重置对话历史"""
        self.history = [{"role": "system", "content": self.system_prompt_content}]
        print(">>> 对话历史已清空")

    def get_history(self) -> List[Dict]:
        """获取当前对话历史"""
        return self.history

    def set_system_prompt(self, system_prompt: str) -> None:
        """设置系统提示词"""
        self.system_prompt_content = system_prompt
        self.clear_history()
