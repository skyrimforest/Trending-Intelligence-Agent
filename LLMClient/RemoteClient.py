import os
from typing import Optional, Generator, List, Dict
from openai import OpenAI

class LLMService:
    def __init__(self, model="glm-4-flash", system_prompt="你是一个有用的AI助手"):
        """
        初始化 LLM 服务
        :param model: 模型名称，默认 glm-4-flash
        :param system_prompt: 默认的系统提示词（用于多轮对话初始化）
        """
        # 1. 初始化客户端
        # 建议：实际生产中尽量不要把 Key 硬编码在代码里，这里保留是为了演示方便
        api_key = os.getenv("ZHIPU_AI_API_KEY", "44b2fde7142d41eaa3781a01e55e4b47.nb45vIZ3CKZRMP0e")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://open.bigmodel.cn/api/paas/v4/",
        )
        self.model = model
        
        # 2. 初始化多轮对话历史 (Stateful)
        self.system_prompt_content = system_prompt
        self.history: List[Dict] = [{"role": "system", "content": system_prompt}]

    # ----------------------
    # 场景一：简单一次性对话 (Stateless)
    # ----------------------
    def ask(self, user_prompt: str, system_prompt: Optional[str] = None, temperature=0.9, json_mode=False) -> Optional[str]:
        """
        发送一次性请求（不保存历史上下文）
        """
        try:
            # 如果没传 system_prompt，使用默认的
            sys_prompt = system_prompt if system_prompt else "你是一个助手"
            
            # 如果开启 JSON 模式，强制在提示词中补充指令，确保模型稳定性
            if json_mode:
                sys_prompt += " (请直接返回纯 JSON 格式数据，不要包含 Markdown 标记)"

            messages = [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ]

            # 构造参数
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "top_p": 0.7
            }
            
            # 启用 JSON 模式 (Zhipu GLM-4 部分版本支持此参数)
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"[Error] LLM 请求失败: {e}")
            return None

    # ----------------------
    # 场景二：流式响应 (Stateless & Streaming)
    # ----------------------
    def ask_stream(self, user_prompt: str, system_prompt: Optional[str] = None) -> Generator[str, None, None]:
        """
        流式发送请求，返回生成器
        """
        try:
            sys_prompt = system_prompt if system_prompt else "你是一个助手"
            messages = [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ]

            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                temperature=0.8
            )

            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            print(f"[Error] 流式请求失败: {e}")
            yield f"Error: {e}"

    # ----------------------
    # 场景三：多轮对话 (Stateful)
    # ----------------------
    def chat(self, user_input: str) -> str:
        """
        多轮对话模式，会自动记录上下文
        """
        try:
            # 1. 添加用户输入到历史
            self.history.append({"role": "user", "content": user_input})
            
            # 2. 调用 API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.history,
                temperature=0.9
            )
            
            # 3. 获取回复并更新历史
            ai_response = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": ai_response})
            
            return ai_response
            
        except Exception as e:
            print(f"[Error] 多轮对话失败: {e}")
            return "抱歉，由于网络或接口错误，我无法回答。"

    def clear_history(self):
        """重置对话历史"""
        self.history = [{"role": "system", "content": self.system_prompt_content}]
        print(">>> 对话历史已清空")

# ==========================================
# 使用示例
# ==========================================

if __name__ == "__main__":
    # 实例化服务
    llm = LLMService(model="glm-4-flash")

    print("--- 1. 测试普通一次性问答 ---")
    res = llm.ask(
        system_prompt="你是一个翻译官", 
        user_prompt="Hello world 翻译成中文"
    )
    print(f"回答: {res}\n")

    print("--- 2. 测试 JSON 模式 ---")
    json_res = llm.ask(
        user_prompt="生成一个包含name和age的JSON示例", 
        json_mode=True
    )
    print(f"JSON回答: {json_res}\n")

    print("--- 3. 测试流式输出 ---")
    print("流式回答: ", end="")
    for chunk in llm.ask_stream("写一段关于春天的简短描述（50字以内）"):
        print(chunk, end="", flush=True)
    print("\n")

    print("--- 4. 测试多轮对话 ---")
    # 第一轮
    print(f"User: 你好，我叫小明。")
    print(f"AI: {llm.chat('你好，我叫小明。')}")
    
    # 第二轮（测试是否记住了名字）
    print(f"User: 我刚才说了我叫什么？")
    print(f"AI: {llm.chat('我刚才说了我叫什么？')}")
    
    # 清空历史
    llm.clear_history()