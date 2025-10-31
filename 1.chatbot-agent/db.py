import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime


class FirebaseDB:

    def __init__(self):
        cred = credentials.Certificate(
            "agent-ca09f-firebase-adminsdk-fbsvc-1713250804.json"
        )
        # firebase 초기화
        firebase_admin.initialize_app(cred)

        self.db = firestore.client()
        self.collection_name = "conversation_history"

    # 대화 기록을 저장하는 함수
    def save_conversation(self, user_message: str, bot_response: str):
        # 대화 기록을 저장할 데이터 생성
        doc_data = {
            "user_message": user_message,
            "bot_response": bot_response,
            "timestamp": datetime.now(),
        }
        # 컬렉션은 collection_name로 생성하고 데이터는 doc_data로 저장 (대화 문서가 저장됨)
        self.db.collection(self.collection_name).add(doc_data)

    # 최근 대화 기록을 가져오는 함수 (최대 10개)
    def get_conversation_context(self, limit=10):
        # 최근 대화 기록을 가져오는 쿼리 생성
        docs = list(
            self.db.collection(self.collection_name)
            .order_by(
                "timestamp", direction="ASCENDING"
            )  # 타임스탬프 기준 오름차순 정렬 (오래된것 부터 가져옴)
            .limit(
                limit
            )  # 대화 내역 최대 10개만 가져오기(토큰 사용량 줄이기 위해 만약 토큰을 좀 낭비하더라도 100개로 써도됨)
            .stream()  # 데이터를 스트림으로 가져오기
        )

        # print("docs: ", docs)

        # 데이터가 없으면 이전 대화 없음 반환
        if not docs:
            return "이전 대화 없음"
        # 데이터가 있으면 최근 대화 기록 반환
        context = "=== 최근 대화 기록 ===\n"
        for i, chat in enumerate(docs, 1):
            context += f"{i}. 사용자: {chat.get("user_message")}\n"
            context += f"     봇: {chat.get("bot_response")}\n\n"

        if len(docs) > limit:
            

        return context


db = FirebaseDB()


def add_to_conversation(user_message, bot_response):
    db.save_conversation(user_message, bot_response)


def get_conversation_context():
    return db.get_conversation_context()
