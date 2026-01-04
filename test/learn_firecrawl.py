import os
import sys
import json
import requests
from typing import List, Optional
from pydantic import BaseModel, Field

# 添加 LLMClient 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from LLMClient.RemoteClient import LLMService


# --- 1. 定义数据结构 (Schema) ---
# 这是我们要提取的目标格式，用 Pydantic 定义，非常标准
class Project(BaseModel):
    rank: int = Field(description="项目的排名")
    name: str = Field(description="项目名称 (例如: owner/repo)")
    description: str = Field(description="项目简介")
    language: str = Field(description="主要编程语言", default="N/A")
    stars_today: str = Field(description="今日新增星数")


class TrendingList(BaseModel):
    projects: List[Project] = Field(description="趋势项目列表")


# --- 2. 核心工具函数：Jina Reader ---
def fetch_page_as_markdown(url: str) -> str:
    """
    使用 Jina Reader 将网页转换为 Markdown
    """
    jina_url = f"https://r.jina.ai/{url}"
    print(f"正在抓取: {jina_url} ...")

    # Jina 不需要 API Key 也可以免费试用，加上 Key 可以提高配额
    # headers = {"Authorization": "Bearer jina_xxx"}
    response = requests.get(jina_url)

    if response.status_code == 200:
        return response.text
    else:
        raise Exception(f"抓取失败: {response.status_code} - {response.text}")


# --- 3. 业务逻辑：抓取 + 提取 ---
def get_github_trending() -> Optional[TrendingList]:
    """获取 GitHub Trending 项目列表（结构化输出）"""
    # A. 抓取网页内容 (Markdown)
    target_url = "https://github.com/trending"
    try:
        markdown_content = fetch_page_as_markdown(target_url)

        markdown_content = markdown_content
        print(f"抓取成功，内容长度: {len(markdown_content)} 字符")

    except Exception as e:
        print(f"抓取阶段出错: {e}")
        return None

    # B. 使用 LLM 进行结构化提取 (Extraction)
    print("正在使用 LLM 解析数据...")

    # 初始化 LLMService
    llm_service = LLMService(
        model="glm-4-flash",
        system_prompt="你是一个专业的数据提取助手，擅长从非结构化文本中提取结构化数据。"
    )

    # 构建提示词，要求返回 JSON 格式
    prompt = f"""
    请从下面的 Markdown 内容中，提取 Github Trending 项目列表。
    只提取前 5 个项目即可。
    
    返回格式：必须是有效的 JSON，结构如下：
    {{
        "projects": [
            {{
                "rank": 1,
                "name": "owner/repo",
                "description": "项目简介",
                "language": "Python",
                "stars_today": "+1000"
            }},
            ...
        ]
    }}
    
    --- 网页内容 ---
    {markdown_content}
    """

    try:
        # 调用 LLM 获取 JSON 响应
        json_response = llm_service.ask(
            user_prompt=prompt,
            json_mode=True
        )

        if not json_response:
            print("LLM 返回空响应")
            return None

        print(f"LLM 原始响应: {json_response[:200]}...")

        # 解析 JSON 为 Pydantic 模型
        result = TrendingList.model_validate_json(json_response)
        return result

    except json.JSONDecodeError as e:
        print(f"JSON 解析失败: {e}")
        print(f"原始响应: {json_response}")
        return None
    except Exception as e:
        print(f"解析阶段出错: {e}")
        return None


# --- 运行 ---
if __name__ == "__main__":
    # 确保设置了 OPENAI_API_KEY 环境变量
    # os.environ["OPENAI_API_KEY"] = "sk-..."

    data = get_github_trending()

    if data:
        print("\n--- 成功提取 GitHub 趋势榜 ---")
        for p in data.projects:
            print(f"[{p.rank}] {p.name}")
            print(f"    语言: {p.language}")
            print(f"    说明: {p.description}")
            print(f"    热度: {p.stars_today}")
            print("-" * 30)
