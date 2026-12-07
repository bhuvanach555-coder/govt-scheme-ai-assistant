import streamlit as st
from src.rag_pipeline import SchemeAssistant

# Page settings
st.set_page_config(
    page_title="Govt Scheme Assistant",
    page_icon="🏛️",
    layout="centered"
)

st.title("🏛️ Government Scheme AI Assistant")
st.caption("Ask questions about Indian Government Schemes in English or Telugu (తెలుగు)")

# SchemeAssistant ni cache chesthunam (prathi message ki reload avvakunda fast ga untundi)
@st.cache_resource
def load_assistant():
    return SchemeAssistant()

with st.spinner("Assistant load avthundi, please wait..."):
    bot = load_assistant()

# Chat history maintain cheyadaniki session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "నమస్కారం! నేను ప్రభుత్వ పథకాల సహాయకుడిని. మీకు ఎలాంటి పథకం గురించి సమాచారం కావాలి? (Eg: విద్యార్థుల స్కాలర్‌షిప్స్, బిజినెస్ లోన్స్, రైతు పథకాలు)"}
    ]

# Patha messages ni screen meeda chupinchadam
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User question type chese input box
user_input = st.chat_input("Mee question ikkada type cheyandi...")

if user_input:
    # 1. User message ni chat lo add cheyadam
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. AI tho answer generate chesi chupinchadam
    with st.chat_message("assistant"):
        with st.spinner("పథకాల సమాచారం వెతుకుతున్నాను..."):
            response = bot.ask(user_input)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})