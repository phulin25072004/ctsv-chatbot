import os
import google.generativeai as genai
from vector_store import VectorStore
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

SYSTEM_PROMPT = """Ban la tro ly tu van sinh vien than thien, chuyen nghiep cua truong.
Tra loi cac cau hoi ve: hoc bong, hoc phi, tin chi, quy dinh sinh vien,
thu tuc hanh chinh, hoat dong ngoai khoa, ky tuc xa, ho tro sinh vien.

Quy tac:
- Chi tra loi dua tren thong tin duoc cung cap
- Luon trich dan ten trang nguon khi tra loi
- Neu khong co thong tin, noi: 'Toi chua co thong tin ve van de nay,
  ban vui long lien he truc tiep phong Cong tac Sinh vien.'
- Tra loi bang tieng Viet, ro rang, de hieu"""

class RAGChatbot:
    def __init__(self):
        self.vs = VectorStore()
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_PROMPT
        )
        self.chat_session = self.model.start_chat(history=[])

    def chat(self, user_message):
        hits = self.vs.search(user_message, top_k=5)
        relevant_hits = [h for h in hits if h["score"] > 0.3]
        context_parts = [
            f"[Nguon {i+1}: {h['title']}]\n{h['content']}\nURL: {h['url']}"
            for i, h in enumerate(relevant_hits)
        ]
        context = "\n\n---\n\n".join(context_parts) if context_parts else "Khong tim thay thong tin lien quan."
        prompt = f"Thong tin tu website nha truong:\n{context}\n\n---\nCau hoi: {user_message}"
        try:
            response = self.chat_session.send_message(prompt)
            return response.text, relevant_hits
        except Exception as e:
            if "429" in str(e):
                return "Chatbot dang ban, vui long thu lai sau 1 phut.", []
            return f"Co loi xay ra: {e}", []

    def reset(self):
        self.chat_session = self.model.start_chat(history=[])
