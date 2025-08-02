import streamlit as st

# 예시용 응답 생성 함수
# 실제론 너의 파일에서 이 함수 가져와야 해
def generate_response(user_input: str) -> str:
    # 여기서 실제 모델이나 로직 처리
    return f"당신이 입력한 내용은 다음과 같습니다:\n\n{user_input}"

# ------------------- Streamlit UI -----------------------

st.set_page_config(page_title="Chatbot Demo", layout="centered")
st.title("🤖 Hypothesis 기반 챗봇")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# 사용자 입력 받기
user_input = st.text_area("메시지를 입력하세요", height=150)
if st.button("전송") and user_input.strip():
    response = generate_response(user_input)

    # 채팅 히스토리에 저장
    st.session_state.chat_history.append(("사용자", user_input))
    st.session_state.chat_history.append(("챗봇", response))

# 채팅 히스토리 보여주기
for sender, message in st.session_state.chat_history:
    with st.chat_message(sender):
        st.markdown(message)
