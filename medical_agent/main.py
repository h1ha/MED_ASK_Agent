from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from agent_graph import app as app_graph

app = FastAPI(title="Medical Agent API")# 创建 FastAPI 应用实例

# 配置 CORS，允许前端跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 定义请求和响应模型
class MedicalRequest(BaseModel):    
    query: str

# 定义响应模型
class MedicalResponse(BaseModel):
    response: str

@app.post("/med", response_model=MedicalResponse)
async def process_medical_query(req: MedicalRequest):
    initial_state = {"query": req.query}
    final_response = "无结论"
    
    try:
        # 执行 LangGraph
        for s in app_graph.stream(initial_state):
            # 打印一下，方便你在控制台看到流转过程（面试演示时也很有用）
            print(f"当前节点输出: {s}")
            
            # --- 适配逻辑开始 ---
            # 检查当前节点是不是我们定义的最后一个节点 "generator"
            if "generator" in s:
                # 获取该节点的输出内容，兼容 final_answer 或 final_response 两种写法
                node_output = s["generator"]
                final_response = node_output.get("final_answer") or node_output.get("final_response") or "无结论"
            # --- 适配逻辑结束 ---
                
    except Exception as e:
        final_response = f"处理时发生错误: {str(e)}"
        print(f"错误详情: {e}")
        
    return MedicalResponse(response=final_response)

if __name__ == "__main__":
    import uvicorn
    # 启动 FastAPI 服务，运行在 8000 端口
    uvicorn.run(app, host="0.0.0.0", port=8000)

