Trending Intelligence Agent

收集网站首页信息，整合网站最新趋势

设计应该划分为：
1. 收集爬取网站最新信息。
2. 整理网站当前数据行程文档。
3. 构建知识图谱、形成整合报告。
4. 分析、获取相关的指标。


面向「趋势」而非单条新闻
支持多源异构信息
自动更新、自动归纳
可量化指标 + 可解释分析


┌─────────────┐
│  Source Hub │  ← 站点配置 / 抓取策略
└─────┬───────┘
      ↓
┌──────────────────┐
│ ① Crawling Agent │  ← 首页 / Feed / API
└─────┬────────────┘
      ↓
┌─────────────────────┐
│ ② Structuring Agent │  ← 文档化、去噪、标准化
└─────┬───────────────┘
      ↓
┌────────────────────────┐
│ ③ Knowledge Agent      │  ← 知识图谱 + 融合报告
└─────┬──────────────────┘
      ↓
┌────────────────────────┐
│ ④ Analytics Agent      │  ← 趋势指标 & 分析
└────────────────────────┘


| 类型      | 示例                             |
| ------- | ------------------------------ |
| 资讯网站首页  | Hacker News / The Verge / 36kr |
| 社交/社区入口 | Reddit / V2EX / X Trending     |
| 技术平台    | GitHub Trending / HuggingFace  |
| 官方公告页   | OpenAI / Google / AWS Blog     |



核心处理流程

去噪
    移除广告、导航词
    合并重复标题（语义去重）

标准化
    时间统一（UTC / 本地）
    分类归一（Tech / Finance / Policy / AI）

语义摘要
    单条摘要（1–2 句）
    多条合并摘要（站点级）

Markdown / JSON（Agent 友好）
向量化入库（Embedding）
时间序列版本化


图谱构建流程

    实体识别（NER + LLM）
    关系抽取（Prompt / 模型）
    跨站点对齐（同义合并）
    时间戳挂载

过去 72 小时内，「LLM 推理优化」在 5 个技术站点中同时出现，
并与以下子主题强相关：
- KV Cache 优化
- 低比特量化
- Edge Inference

其中 llama.cpp 成为跨平台共同焦点项目。


核心指标设计
1. 热度类

    Mention Count

    Rank Delta

    Cross-site Frequency

2. 增长类

    Momentum（Δ mentions / Δ time）

    Acceleration（二阶变化）

3. 融合类

    Topic Co-occurrence

    Graph Centrality（PageRank）

4. 稳定性

    Trend Half-life

    波动指数


高级分析能力
    趋势分层（短期 / 中期 / 长期）
    异常爆发检测
    “假热点”过滤（单站点噪声）


| Agent           | 职责   |
| --------------- | ---- |
| Scout Agent     | 抓取   |
| Curator Agent   | 整理摘要 |
| Librarian Agent | 知识建模 |
| Analyst Agent   | 指标分析 |
| Reporter Agent  | 对外输出 |


可基于：

    LangGraph / CrewAI
    自研 FSM / DAG
    RAG + Memory

八、适用场景

    技术趋势雷达（AI / 云 / 开源）
    投研信息聚合
    企业竞争情报
    舆情 / 风险预警


你的 Trending Agent：

    是 流式、时序、趋势型数据

    强调 分析、关系、指标

    强调 Agent 执行流程

而 RAGFlow：

    假设“文档是稳定的”

    假设“问题是用户问出来的”

    流程是“黑盒的”

什么时候可以用 RAGFlow？

✔️ 你后期想做一个：

    “趋势报告 + 历史知识的问答界面”

这时可以：

    RAGFlow 管文档
    LangGraph 管 Agent