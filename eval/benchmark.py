import time
import asyncio
from agents.law_agent.graph import law_agent_app
from langchain_core.messages import HumanMessage

queries = [
    "Thủ tục đăng ký kinh doanh công ty TNHH 1 thành viên thế nào?", # Law
    "Cho tôi xem báo cáo doanh thu quý 1",                           # Finance
    "Luật sở hữu trí tuệ quy định sao về bản quyền phần mềm?",      # Law
    "Tỷ suất lợi nhuận ròng (Net Profit Margin) tính thế nào?"       # Finance
]

async def run_query(query: str):
    return await law_agent_app.ainvoke({"messages": [HumanMessage(content=query)]})

async def run_parallel():
    start_time = time.time()
    # Chạy tất cả các task cùng lúc
    results = await asyncio.gather(*(run_query(q) for q in queries))
    end_time = time.time()
    return end_time - start_time

def run_sequential():
    start_time = time.time()
    # Chạy từng task một chờ xong mới chạy tiếp
    for q in queries:
        # Chạy đồng bộ (bỏ qua async/await trong thực tế bằng invoke)
        law_agent_app.invoke({"messages": [HumanMessage(content=q)]})
    end_time = time.time()
    return end_time - start_time

if __name__ == "__main__":
    seq_time = run_sequential()
    print(f"Thời gian chạy Sequential: {seq_time:.2f}s")
    
    par_time = asyncio.run(run_parallel())
    print(f"Thời gian chạy Parallel: {par_time:.2f}s")
    
    speedup = seq_time / par_time
    print(f"Speedup thực tế: {speedup:.2f}x")