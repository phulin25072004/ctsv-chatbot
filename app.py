import streamlit as st
from rag_pipeline import RAGChatbot

st.set_page_config(page_title="Chatbot Tu Van Sinh Vien", page_icon="🎓", layout="centered")
st.markdown("""
<style>
.source-box {
    background:#f0f7ff; border-left:3px solid #1a73e8;
    padding:8px 12px; border-radius:4px;
    font-size:0.8em; margin-top:8px;
}
</style>""", unsafe_allow_html=True)

st.title("🎓 Chatbot Tư Vấn Sinh Viên")
st.caption("Powered by Google Gemini 1.5 Flash · Miễn phí")

@st.cache_resource
def load_chatbot():
    return RAGChatbot()

chatbot = load_chatbot()

with st.sidebar:
    st.header("⚙️ Cài đặt")
    show_sources = st.toggle("Hiện nguồn tham khảo", value=True)
    if st.button("🗑️ Xóa lịch sử"):
        st.session_state.messages = []
        chatbot.reset()
        st.rerun()
    st.markdown("---")
    st.markdown("**Gợi ý câu hỏi:**")
    for q in ["Học bổng có những loại nào?",
               "Thủ tục bảo lưu học tập?",
               "Quy định điểm rèn luyện?"]:
        if st.button(q, use_container_width=True):
            st.session_state.pending = q

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if show_sources and msg.get("sources"):
            with st.expander("📚 Nguồn"):
                for s in msg["sources"]:
                    st.markdown(
                        f'<div class="source-box">📄 <b>{s["title"]}</b> (score:{s["score"]})<br>'
                        f'<a href="{s["url"]}" target="_blank">{s["url"]}</a></div>',
                        unsafe_allow_html=True)

prompt = st.chat_input("Bạn cần hỏi gì?")
if not prompt and "pending" in st.session_state:
    prompt = st.session_state.pop("pending")

if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("🔍 Đang tìm kiếm..."):
            answer, sources = chatbot.chat(prompt)
        st.markdown(answer)
        if show_sources and sources:
            with st.expander("📚 Nguồn"):
                for s in sources:
                    st.markdown(
                        f'<div class="source-box">📄 <b>{s["title"]}</b> (score:{s["score"]})<br>'
                        f'<a href="{s["url"]}" target="_blank">{s["url"]}</a></div>',
                        unsafe_allow_html=True)
    st.session_state.messages.append({"role":"assistant","content":answer,"sources":sources})
