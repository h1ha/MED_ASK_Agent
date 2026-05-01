from neo4j import GraphDatabase

# 1. 配置信息 (确保密码和你本地一致)
URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "12345678"

# 2. 准备数据语句列表 (逐条执行，绕过驱动限制)
CYPHER_STATEMENTS = [
    "MATCH (n) DETACH DELETE n",  # 清理旧数据
    "MERGE (d1:Disease {name: '原发性高血压', level: '慢性病', department: '心血管内科'})",
    "MERGE (d2:Disease {name: '2型糖尿病', level: '慢性病', department: '内分泌科'})",
    "MERGE (s1:Symptom {name: '头痛'})",
    "MERGE (s2:Symptom {name: '眩晕'})",
    "MERGE (s3:Symptom {name: '多尿'})",
    "MERGE (s4:Symptom {name: '多饮'})",
    "MERGE (dr1:Drug {name: '氨氯地平', type: '降压药'})",
    "MERGE (dr2:Drug {name: '二甲双胍', type: '降糖药'})",
    # 建立关系
    "MATCH (s:Symptom {name: '头痛'}), (d:Disease {name: '原发性高血压'}) MERGE (s)-[:相关症状]->(d)",
    "MATCH (s:Symptom {name: '眩晕'}), (d:Disease {name: '原发性高血压'}) MERGE (s)-[:相关症状]->(d)",
    "MATCH (s:Symptom {name: '多尿'}), (d:Disease {name: '2型糖尿病'}) MERGE (s)-[:相关症状]->(d)",
    "MATCH (s:Symptom {name: '多饮'}), (d:Disease {name: '2型糖尿病'}) MERGE (s)-[:相关症状]->(d)",
    "MATCH (d:Disease {name: '原发性高血压'}), (dr:Drug {name: '氨氯地平'}) MERGE (d)-[:常用药物]->(dr)",
    "MATCH (d:Disease {name: '2型糖尿病'}), (dr:Drug {name: '二甲双胍'}) MERGE (d)-[:常用药物]->(dr)"
]

class MedicalDataIngester:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def run_ingest(self):
        with self.driver.session() as session:
            print(">>> 正在使用原生驱动注入图数据（跳过 APOC 检查）...")
            for statement in CYPHER_STATEMENTS:
                session.run(statement)
            
            # 统计结果
            res = session.run("MATCH (n) RETURN count(n) as count").single()
            print(f"✅ 成功！当前图中节点总数: {res['count']}")

if __name__ == "__main__":
    ingester = MedicalDataIngester(URI, USER, PASSWORD)
    try:
        ingester.run_ingest()
        print("\n💡 演示准备：现在打开 Neo4j Browser，输入 'MATCH (n) RETURN n' 即可看到图谱！")    
    finally:
        ingester.close()