import os
from typing import TypedDict, List
from langgraph.graph import StateGraph, END

# 核心依赖
from langchain_openai import ChatOpenAI
from langchain_community.graphs import Neo4jGraph
from pymilvus import MilvusClient
from langchain_community.embeddings import JinaEmbeddings

# --- 1. 定义状态 (State) ---
# 整个 Agent 的共享内存，定义了数据流转的 Schema
class AgentState(TypedDict):
    query: str           # 用户原始问题
    symptoms: List[str]  # 抽取出的症状列表
    diseases: List[str]  # 匹配到的疾病列表
    kg_data: str         # 从 Neo4j 拿到的三元组事实
    rag_context: str     # 从 Milvus 拿到的临床指南片段
    final_answer: str    # 最终生成的专业建议

# --- 2. 医疗引擎封装 (驱动层) ---
class MedicalEngine:
    def __init__(self):
        # 1. 初始化 DeepSeek (大语言模型)
        self.llm = ChatOpenAI(
            model='deepseek-chat', 
            openai_api_key='sk-b18a3781ec3140ab8146f47b001db607', 
            openai_api_base='https://api.deepseek.com/v1',
            temperature=0
        )

        # 2. 初始化 Neo4j (知识图谱)
        # 增加 enhanced_schema=False 解决你刚才遇到的 APOC 插件缺失报错
        self.kg = Neo4jGraph(
            url="bolt://localhost:7687", 
            username="neo4j", 
            password="12345678",
            enhanced_schema=False 
        )

        # 3. 初始化 Milvus (向量数据库)
        # 使用你截图中的 MilvusClient 方式，对应数据库 hzr_LLM
        self.milvus_client = MilvusClient(
            uri="http://127.0.0.1:19530",
            token="root:Milvus",
            db_name="medical"
        )
        self.collection_name = "medical"

        # 4. 初始化 Jina Embeddings (向量模型)
        # 维度设为 768，确保与你创建 Collection 时一致
        self.embeddings = JinaEmbeddings(
            jina_api_key="jina_51393a0887ca41789c7066c666173894Wx6esJox4-tzhzBhcL4r_lphafQP", 
            model_name="jina-embeddings-v2-base-zh"
        )

    def extract_symptoms(self, query: str) -> List[str]:
        """[步骤1]：使用 LLM 从对话中提取症状实体"""
        prompt = f"你是一个医学实体提取专家。请从以下描述中提取症状关键词，仅输出关键词并用英文逗号分隔：{query}"
        res = self.llm.invoke(prompt)
        return [s.strip() for s in res.content.split(",")]

    def query_neo4j(self, symptoms: List[str]):
        """[步骤2 & 4]：知识图谱事实检索"""
        # 查询关系：症状 -> 疾病 -> 常用药物
        cypher = """
        MATCH (s:Symptom)-[:相关症状]->(d:Disease)-[:常用药物]->(dr:Drug)
        WHERE s.name IN $symptoms
        RETURN d.name as disease, collect(dr.name) as drugs
        """
        results = self.kg.query(cypher, {"symptoms": symptoms})
        
        diseases = [r['disease'] for r in results]
        # 结构化图谱事实：让 LLM 知道这些是确凿的知识
        kg_info = "; ".join([f"疾病:{r['disease']}(建议药物:{','.join(r['drugs'])})" for r in results])
        return diseases, kg_info

    def query_milvus(self, query: str):
        """[步骤3]：向量数据库诊疗指南检索"""
        # 1. 向量化用户问题
        query_vector = self.embeddings.embed_query(query)
        # 2. 执行向量搜索
        search_res = self.milvus_client.search(
            collection_name=self.collection_name,
            data=[query_vector],
            limit=2, # 取最相关的2条指南
            output_fields=["text"]
        )
        # 3. 拼接文本片段
        context = ""
        for hits in search_res:
            for hit in hits:
                context += hit['entity'].get('text', '') + "\n"
        return context

# --- 3. 定义图节点 (Nodes) ---
# 每个节点负责修改 State 中的特定字段
engine = MedicalEngine()

def node_extract(state: AgentState):
    print(">>> 正在提取症状...")
    symptoms = engine.extract_symptoms(state["query"])
    return {"symptoms": symptoms}

def node_kg_lookup(state: AgentState):
    print(">>> 正在查询 Neo4j 知识图谱...")
    diseases, kg_info = engine.query_neo4j(state["symptoms"])
    return {"diseases": diseases, "kg_data": kg_info}

def node_rag_lookup(state: AgentState):
    print(">>> 正在检索 Milvus 诊疗指南...")
    context = engine.query_milvus(state["query"])
    return {"rag_context": context}

def node_generator(state: AgentState):
    print(">>> 正在生成最终决策建议...")
    prompt = f"""
    你是一个专业的慢病管理助手。请基于以下权威数据回答用户问题。
    
    【知识图谱事实】: {state['kg_data']}
    【诊疗指南依据】: {state['rag_context']}
    【用户描述】: {state['query']}
    
    请输出结构化回答：
    1. 风险判断（基于指南）
    2. 建议方案（结合图谱药物与指南干预）
    3. 医生提醒。
    """
    res = engine.llm.invoke(prompt)
    return {"final_answer": res.content}

# --- 4. 构建 LangGraph 工作流 (编排) ---
builder = StateGraph(AgentState)

# 注册节点
builder.add_node("extractor", node_extract)
builder.add_node("kg_lookup", node_kg_lookup)
builder.add_node("rag_lookup", node_rag_lookup)
builder.add_node("generator", node_generator)

# 设置逻辑连线 (1 -> 2 -> 3 -> 4)
builder.set_entry_point("extractor")
builder.add_edge("extractor", "kg_lookup")
builder.add_edge("kg_lookup", "rag_lookup")
builder.add_edge("rag_lookup", "generator")
builder.add_edge("generator", END)

# 编译成可执行应用
app = builder.compile()

# --- 5. 测试入口 ---
if __name__ == "__main__":
    test_input = {"query": "我最近老是头痛，感觉眩晕，我有高血压病史"}
    
    # 模拟运行
    print("\n--- 启动医疗 Agent 推理链路 ---\n")
    # 使用 stream 模式可以打印出每个节点的中间状态，演示效果极佳
    for event in app.stream(test_input):
        for node, value in event.items():
            print(f"节点 [{node}] 处理完成")
            
    # 最后打印出完整的 AI 回答
    print("\nAI 建议结果：\n", event[node]['final_answer'])