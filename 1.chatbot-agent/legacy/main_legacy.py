import os
from telegram import Update
from typing_extensions import TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from env import TELEGRAM_BOT_TOKEN
from env import TELEGRAM_BOT_TOKEN, OPENAI_API_KEY

# 환경변수를 자동으로 읽어옴
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


# 에이전트 상태 정의 (타이핑)
class AgentState(TypedDict):

    user_query: str  # 문자열로 받음
    messages: list  # 리스트로 받음


def create_workflow():
    """
    사용자가 보낸 메세지를 분석하는 쿼리와 응답을 생성하는 모듈
    START -> analyze_query -> generate_response -> END
    """

    # 1. LLM (모델 초기화)
    model = ChatOpenAI(model="gpt-4o-mini")

    # 2. 노드 함수들 정의 (각 노드는 State를 입력받아 업데이트된 State를 반환)
    def analyze_query_node(state: AgentState) -> AgentState:
        user_query = state["user_query"]

        system_msg = SystemMessage(
            content="""
        당신은 전문 AI 어시스턴트입니다.
        사용자의 질문에 대해 정확하고 친절한 한국어 답변을 제공하세요.
        """
        )

        return {
            "messages": [system_msg, HumanMessage(content=user_query)],
            "user_query": user_query,
        }

    def generate_response_node(state: AgentState) -> AgentState:

        messages = state["messages"]
        response = model.invoke(messages)

        return {"messages": [response], "user_query": state["user_query"]}

    # 3. 그래프 생성 및 구성
    workflow = StateGraph(AgentState)

    # 4. 노드 추가
    workflow.add_node("analyze_query_node", analyze_query_node)
    workflow.add_node("generate_response_node", generate_response_node)

    # 5. 엣지 추가
    workflow.add_edge(START, "analyze_query_node")
    workflow.add_edge("analyze_query_node", "generate_response_node")
    workflow.add_edge("generate_response_node", END)

    # 6. 그래프 컴파일
    return workflow.compile()


class ChatBot:
    # 초기화 메서드
    def __init__(self):
        self.workflow = create_workflow()

    def process_message(self, user_message: str) -> str:
        initial_state: AgentState = {"messages": [], "user_query": user_message}

        result = self.workflow.invoke(initial_state)
        # print(result)

        messages = result["messages"]

        ai_message = messages[0].content

        return ai_message


def agent(message: str) -> str:
    return f"[{message}] 받았고 특정 처리를 하겠습니다."


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    # 유저가 보내는 메세지가 없으면 종료
    if update.message is None or update.message.text is None:
        return

    # 유저가 메세지를 보냈을 때만 유저 메세지를 받아옴
    user_message = update.message.text

    # print(f"User message: {user_message}")

    result = ChatBot().process_message(user_message)

    await update.message.reply_text(result)  #  유저가 보낸 메세지에 대한 응답 보내기


app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT, handle_message))

# 봇 실행
app.run_polling()
