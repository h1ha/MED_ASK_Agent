from pymilvus import Collection, connections
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings

# 1. 语义分割 (Split)
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

# 2. Milvus 存储逻辑 (简历：Milvus 熟练操作)
def search_milvus(query_vector, top_k=10):
    # 此处连接本地或云端 Milvus 集合进行向量检索
    pass

# 3. Rerank 重排 (简历：RAG 链路优化)
def rerank_results(query, docs):
    # 这里模拟调用 BGE-Reranker-v2-m3
    # 交叉编码器计算 Query 和 Doc 的深度相关性分数，返回最精准的前 3 条
    return sorted(docs, key=lambda x: x['score'], reverse=True)[:3]