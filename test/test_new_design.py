import os
import json
from typing import Optional

# 假设你的目录结构如下，请根据实际情况调整导入路径
from trending.Collector.JiraCollector import JinaCollector
from trending.Extractor.LangWebExtractor import (
    langextract_style_extractor,
    GitHubTrendingSchema,
)
from trending.Extractor.PromptWebExtractor import pure_prompt_extractor

from trending.LLMClient.RemoteClient import LLMService
from trending.Log.PipelineLogger import PipelineLogger

# --- 这里为了演示，简易模拟你之前的定义 ---


def run_test():
    # 1. 初始化基础设施
    # 注意：确保你的环境变量中有对应的 API Key
    target_url = "https://github.com/trending"

    print("🚀 [Step 1/4] 初始化 Collector...")
    collector = JinaCollector()  # 使用上一步定义的类

    print(f"📡 [Step 2/4] 正在抓取网页: {target_url}")
    collect_result = collector.collect(target_url)

    if collect_result["status"] != "success":
        print(f"❌ 抓取失败: {collect_result['error']}")
        return

    markdown_content = collect_result["content"]
    print(f"✅ 抓取成功，获取到 {len(markdown_content)} 字符的 Markdown 内容。")

    # 2. 初始化 LLM Service
    # 建议使用 flash 模型，速度快且适合这种结构化提取任务
    llm_service = LLMService(model="glm-4-flash")

    # --- 测试方案 A: Pure Prompt Extractor ---
    print("\n🧠 [Step 3/4] 运行: Pure Prompt Extractor (自然语言驱动)...")
    try:
        raw_result_a = pure_prompt_extractor(markdown_content, llm_service)
        # 纯 Prompt 返回的是字符串 JSON，需要解析一下看对不对
        parsed_a = json.loads(raw_result_a)
        print(f"👉 方案 A 提取了 {len(parsed_a.get('projects', []))} 个项目。")
    except Exception as e:
        print(f"❌ 方案 A 出错: {e}")

    # --- 测试方案 B: LangExtract Style Extractor ---
    print("\n🧪 [Step 4/4] 运行: LangExtract Style Extractor (Schema 驱动)...")
    try:
        # 这个返回的是 GitHubTrendingSchema 对象，自带 Pydantic 校验
        result_b = langextract_style_extractor(markdown_content, llm_service)
        print(f"👉 方案 B 提取了 {len(result_b.projects)} 个项目。")

        # 打印前 3 个看看效果
        print("\n--- 提取样本 (Top 3) ---")
        for p in result_b.projects[:3]:
            print(f"[{p.rank}] {p.name} | ⭐ {p.stars_today} | 语言: {p.language}")
    except Exception as e:
        print(f"❌ 方案 B 出错: {e}")

    # 3. 结果汇总
    print("\n" + "=" * 50)
    print("📊 测试总结")
    print(f"耗时统计: {collect_result['metadata']['latency_ms']} ms (仅抓取)")
    print("状态: 管线运行完毕")
    print("=" * 50)


def run_debug_test():
    logger = PipelineLogger()
    collector = JinaCollector()
    llm_service = LLMService(model="glm-4-flash")
    target_url = "https://github.com/trending"

    # --- 阶段 1: 抓取 ---
    print("📡 正在抓取...")
    collect_result = collector.collect(target_url)
    logger.save_markdown("01_raw_crawl", collect_result.get("content", ""))
    logger.save_json("01_crawl_metadata", collect_result)

    if collect_result["status"] != "success":
        return

    # --- 阶段 2: 提取方案 A ---
    print("🧠 运行方案 A (Pure Prompt)...")
    try:
        raw_a = pure_prompt_extractor(collect_result["content"], llm_service)
        logger.save_text("02_pure_prompt_raw_response", raw_a)
        # 这里可以尝试解析并保存
    except Exception as e:
        logger.save_text("02_pure_prompt_error", str(e))

    # --- 阶段 3: 提取方案 B ---
    print("🧪 运行方案 B (LangExtract)...")
    schema_definition = GitHubTrendingSchema.model_json_schema()
    logger.save_json(
        "03_schema_definition", schema_definition
    )  # 看看发给 LLM 的结构对不对

    try:
        # 我们稍微拆解一下 langextract_style_extractor 以便记录中间过程
        prompt = f"Based on Schema: {json.dumps(schema_definition)} extract from: {collect_result['content']}"
        logger.save_text("03_final_prompt", prompt)

        raw_json_b = llm_service.ask(user_prompt=prompt, json_mode=True)
        logger.save_text("03_langextract_raw_response", raw_json_b)  # 这里是关键！

        # Pydantic 校验
        result_b = GitHubTrendingSchema.model_validate_json(raw_json_b)
        print("✅ 方案 B 提取成功")
    except Exception as e:
        print(f"❌ 方案 B 失败，错误已记录到日志")
        logger.save_text("03_langextract_error", str(e))


if __name__ == "__main__":
    run_debug_test()
