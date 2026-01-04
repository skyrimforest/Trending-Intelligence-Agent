from neo4j import GraphDatabase
import logging


class Neo4jManager:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        logging.info("Neo4j 连接成功")

    def close(self):
        self.driver.close()

    # --- 1. 低级接口：通用执行 ---
    def execute_query(self, query, parameters=None):
        """通用查询，返回原始 Record 列表"""
        with self.driver.session() as session:
            result = session.run(query, parameters)
            return [record for record in result]

    # --- 2. 高级接口：SET 操作 (写) ---
    def create_project_node(self, project_data: dict):
        """创建或更新项目节点"""
        cypher = """
        MERGE (p:Project {name: $name})
        SET p.rank = $rank,
            p.description = $description,
            p.stars_today = $stars_today,
            p.updated_at = datetime()
        WITH p
        MERGE (l:Language {name: $language})
        MERGE (p)-[:WRITTEN_IN]->(l)
        RETURN p
        """
        params = {
            "name": project_data["name"],
            "rank": project_data["rank"],
            "description": project_data["description"],
            "language": project_data.get("language", "N/A"),
            "stars_today": project_data["stars_today"],
        }
        return self.execute_query(cypher, params)

    # --- 3. 高级接口：GET 操作 (读) ---
    def get_project_by_name(self, name):
        """根据名称获取项目详情"""
        cypher = "MATCH (p:Project {name: $name}) RETURN p"
        records = self.execute_query(cypher, {"name": name})
        return records[0]["p"] if records else None

    def get_projects_by_language(self, language):
        """获取某种语言的所有热门项目"""
        cypher = """
        MATCH (p:Project)-[:WRITTEN_IN]->(l:Language {name: $language})
        RETURN p.name AS name, p.stars_today AS stars
        ORDER BY p.stars_today DESC
        """
        return self.execute_query(cypher, {"language": language})

    def clear_database(self):
        self.execute_query("MATCH (n) DETACH DELETE n")


def sync_trending_to_neo4j(data):
    # 1. 初始化连接 (使用你映射的 7688 端口)
    db = Neo4jManager("bolt://localhost:7688", "neo4j", "12345678")

    try:
        print("🛠️ 正在将提取的数据同步至知识图谱...")
        for project in data["projects"]:
            db.create_project_node(project)
            print(f"✅ 已记录节点: {project['name']}")

        print("✨ 同步完成！")
    finally:
        db.close()
