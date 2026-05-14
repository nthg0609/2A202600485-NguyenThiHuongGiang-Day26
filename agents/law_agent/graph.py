from typing import TypedDict, Literal, List
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, BaseMessage
from langchain_openai import ChatOpenAI
from agents.finance_agent import finance_agent_node

# 1. Định nghĩa State của Graph
class AgentState(TypedDict):
    messages: List[BaseMessage]
    intent: str  # Lưu kết quả phân loại: 'law' hoặc 'finance'

llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

# 2. Node Router: Phân loại câu hỏi
def intent_classifier_node(state: AgentState):
    query = state["messages"][-1].content
    prompt = f"Phân loại câu hỏi sau thuộc về 'law' (luật) hay 'finance' (tài chính). Chỉ trả về 1 từ duy nhất: {query}"
    
    response = llm.invoke(prompt)
    intent = response.content.strip().lower()
    
    # Mặc định về law nếu không rõ ràng
    if intent not in ["law", "finance"]:
        intent = "law"
        
    return {"intent": intent}

# 3. Node xử lý nội bộ của Law Agent
def law_processor_node(state: AgentState):
    # Logic tư vấn luật gốc của agent
    return {"messages": [HumanMessage(content="[Law Agent] Đây là tư vấn pháp lý...")]}

# 4. Hàm điều hướng (Conditional Routing)
def route_next_agent(state: AgentState) -> Literal["law_processor_node", "finance_delegate_node"]:
    if state["intent"] == "finance":
        return "finance_delegate_node"
    return "law_processor_node"

# 5. Khởi tạo Graph
workflow = StateGraph(AgentState)

# Thêm các node
workflow.add_node("intent_classifier", intent_classifier_node)
workflow.add_node("law_processor_node", law_processor_node)
workflow.add_node("finance_delegate_node", finance_agent_node) # Gọi sang Finance Agent

# Kết nối các edges
workflow.add_edge(START, "intent_classifier")

# Conditional Edge từ Router sang các node xử lý
workflow.add_conditional_edges(
    "intent_classifier",
    route_next_agent
)

# Kết thúc luồng
workflow.add_edge("law_processor_node", END)
workflow.add_edge("finance_delegate_node", END)

law_agent_app = workflow.compile()