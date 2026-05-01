from pymilvus import MilvusClient
from langchain_community.embeddings import JinaEmbeddings
import time

# 1. 配置参数
JINA_KEY = "jina_51393a0887ca41789c7066c666173894Wx6esJox4-tzhzBhcL4r_lphafQP"
COLLECTION_NAME = "medical"
DB_NAME = "medical"

# 2. 初始化 Jina Embedding (维度 768)
embeddings_model = JinaEmbeddings(
    jina_api_key=JINA_KEY, 
    model_name="jina-embeddings-v2-base-zh"
)

# 3. 连接 Milvus
client = MilvusClient(
    uri="http://127.0.0.1:19530",
    token="root:Milvus",
    db_name=DB_NAME
)
print("✅ 已连接到 Milvus 数据库！")

# 4. 准备高质量医疗指南数据 (模拟 Chunking 后的片段)
medical_knowledge = [
    # --- 高血压指南 ---
    "【高血压诊断标准】在未使用降压药物的情况下，非同日3次测量血压，收缩压≥140mmHg和（或）舒张压≥90mmHg可诊断为高血压。",
    "【高血压分级】一级高血压：收缩压140-159或舒张压90-99；二级高血压：收缩压160-179或舒张压100-109；三级高血压：收缩压≥180或舒张压≥110。",
    "【高血压药物建议】对于二级及以上高血压或高危患者，应立即启动降压药物治疗。常用药物包括钙通道阻滞剂（CCB）、ACEI、ARB、利尿剂等。",
    "【高血压生活干预】每日食盐摄入量应控制在6克以下，减少摄入富含油脂和胆固醇的食物，坚持每周至少150分钟的中等强度运动。",
    "【高血压紧急预警】若血压突然升高至180/110mmHg以上，并伴有头痛、眩晕、胸闷、视力模糊等症状，提示可能发生高血压危象，应立即就医。",
    
    # --- 糖尿病指南 ---
    "【糖尿病诊断标准】典型糖尿病症状（多饮、多尿、多食、体重下降）加上随机血糖≥11.1mmol/L，或空腹血糖（FBG）≥7.0mmol/L。",
    "【糖尿病控制目标】一般成人糖尿病患者的空腹血糖控制目标为4.4-7.0mmol/L，非空腹血糖目标为<10.0mmol/L。",
    "【糖尿病用药原则】2型糖尿病药物治疗首选二甲双胍。若单药治疗3个月后血糖仍不达标，应考虑联合用药或加用胰岛素。",
    "【糖尿病并发症监控】糖尿病患者应每年至少进行一次眼底检查和尿微量白蛋白检测，以预防视网膜病变和糖尿病肾病。",
    "【低血糖预警】若血糖低于3.9mmol/L，可能出现心悸、出汗、手抖、饥饿感等低血糖症状。应立即补充15克碳水化合物（如糖水或饼干）。"
]

def init_and_ingest():
    # 5. 如果集合存在，先删除（保证重新运行数据干净）
    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)

    # 6. 创建 Collection (重要：维数必须 768)
    client.create_collection(
        collection_name=COLLECTION_NAME,
        dimension=768,
        auto_id=True,
        metric_type="L2"
    )
    print(f"✅ 集合 {COLLECTION_NAME} 已重置")

    # 7. 批量向量化并插入
    print("正在调用 Jina API 进行向量化，请稍候...")
    vectors = embeddings_model.embed_documents(medical_knowledge)
    
    data = [
        {"vector": v, "text": t} 
        for v, t in zip(vectors, medical_knowledge)
    ]
    
    client.insert(collection_name=COLLECTION_NAME, data=data)
    print(f"🚀 成功存入 {len(data)} 条医疗权威指南片段！")

    

if __name__ == "__main__":
    init_and_ingest()