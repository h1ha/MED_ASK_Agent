from langchain_community.graphs import Neo4jGraph

class MedicalKGEngine:
    def __init__(self):
        # 请替换为你的 Neo4j 配置
        self.graph = Neo4jGraph(
            url="bolt://localhost:7687", 
            username="neo4j", 
            password="12345678"
        )

    def find_diseases_by_symptoms(self, symptoms: list):
        """步骤2：根据提取的症状，在图中检索对应的疾病"""
        query = """
        MATCH (s:Symptom)-[:INDICATES]->(d:Disease)
        WHERE s.name IN $symptoms
        RETURN DISTINCT d.name as disease
        """
        result = self.graph.query(query, params={"symptoms": symptoms})
        return [r['disease'] for r in result]

    def find_treatments_by_diseases(self, diseases: list):
        """步骤4：根据疾病名称，在图中检索治疗方案/药物"""
        query = """
        MATCH (d:Disease)-[:HAS_TREATMENT]->(t:Treatment)
        WHERE d.name IN $diseases
        RETURN DISTINCT t.name as treatment
        """
        result = self.graph.query(query, params={"diseases": diseases})
        return [r['treatment'] for r in result]