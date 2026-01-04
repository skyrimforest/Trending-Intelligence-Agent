
def pure_prompt_extractor(markdown_content: str, llm_service):
    # 所有的提取逻辑、约束、字段定义都在这个大字符串里
    system_prompt = "你是一个专业的数据抓取助手。你必须严格按照用户的 JSON 格式要求输出，不要包含任何解释文字。"

    user_prompt = f"""
    任务：从下方的 Github Trending 网页内容中提取项目信息。
    
    提取要求：
    1. 提取每一个项目条目。
    2. 字段包括：rank(数字), name(仓库名), description(简介), language(语言), stars_today(新增星数)。
    
    输出格式示例：
    {{
      "projects": [
        {{"rank": 1, "name": "user/repo", "description": "...", "language": "...", "stars_today": "..."}}
      ]
    }}

    --- 内容开始 ---
    {markdown_content}
    """

    # 直接调用，不依赖代码逻辑，全靠 LLM 理解 Prompt
    return llm_service.ask(user_prompt, system_prompt=system_prompt, json_mode=True)
