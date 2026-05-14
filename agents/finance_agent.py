from langchain_core.messages import HumanMessage

def finance_agent_node(state: dict):
    """Xử lý các logic khi được Law Agent ủy thác."""
    query = state.get("messages")[-1].content
    
    # Ở đây tích hợp LLM gọi API thực tế. Tạm thời mock data.
    response = f"[Finance Agent] Đã phân tích dữ liệu tài chính cho yêu cầu: '{query}'"
    return {"messages": [HumanMessage(content=response)]}