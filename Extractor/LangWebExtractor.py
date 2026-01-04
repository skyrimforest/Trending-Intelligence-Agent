from pydantic import BaseModel, Field
from typing import List
from typing import List, Optional

# 1. 这种方式下，Pydantic 描述就是“提取规则”
class GitHubProject(BaseModel):
    rank: int = Field(..., description="The numerical position in the trending list")
    name: str = Field(..., description="Full repository name, e.g., 'owner/repo'")
    description: str = Field(..., description="Brief summary of what the project does")
    language: Optional[str] = Field(None, description="Primary coding language used")
    stars_today: str = Field(..., description="The number of stars gained today, usually starts with '+'")

class GitHubTrendingSchema(BaseModel):
    projects: List[GitHubProject]

# 2. 模拟 LangExtract 的提取逻辑
def langextract_style_extractor(content: str, llm_service):
    """
    这种方式下，我们不写具体的“提取过程”提示词，
    而是将 Schema 的 JSON 定义传给模型。
    """
    # 获取 Schema 的定义（描述信息）
    schema_definition = GitHubTrendingSchema.model_json_schema()
    
    # 指令非常简短，核心在于让 LLM 遵循 Schema
    prompt = f"""
    Based on the provided Schema, extract structured data from the document.
    
    [SCHEMA]:
    {schema_definition}

    [DOCUMENT]:
    {content}
    """
    
    # 提取结果并自动映射回模型
    raw_json = llm_service.ask(user_prompt=prompt, json_mode=True)
    return GitHubTrendingSchema.model_validate_json(raw_json)