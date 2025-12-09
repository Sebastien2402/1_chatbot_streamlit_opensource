import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
import sys
from log_color_Formatter import ColorFormatter

logger = logging.getLogger(__name__)

def configure_terminal_logger():
    """Configures a console logger with a color formatter, and clears existing handlers."""
    logging.getLogger().handlers.clear()
    log_level_str = os.environ.get("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_str, logging.INFO)
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    console_handler = logging.StreamHandler(sys.stdout)
    formatter = ColorFormatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    for name in ["uvicorn", "uvicorn.error", "uvicorn.access", "werkzeug", "asyncio"]:
        logging.getLogger(name).handlers.clear()
configure_terminal_logger()

env_path = Path(__file__).resolve().parent.parent / ".env" 
load_dotenv(dotenv_path=env_path)

# --- Initialisation de l'historique ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- Initialisation du LLM Nvidia ---
logger.info("Executing LLM..") 
if "llm" not in st.session_state:
    st.session_state.llm = ChatOpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key= os.getenv("NVIDIA_API_KEY"),
        model="moonshotai/kimi-k2-instruct-0905",
        temperature=0.2
    )

llm = st.session_state.llm

# --- Configuration de la page Streamlit ---
st.set_page_config(page_title="1 CHATBOT", layout="centered")
st.title("AI Chatbot")
st.subheader("Built with open-source Nvidia models (Moonshot AI)")

# --- Affichage de l'historique de chat ---
for msg in st.session_state.chat_history:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.write(msg.content)

# --- Input utilisateur ---
user_input = st.chat_input("Please enter your message here..")

if user_input:
    # Ajouter le message utilisateur à l'historique
    user_msg = HumanMessage(content=user_input)
    st.session_state.chat_history.append(user_msg)
    with st.chat_message("user"):
        st.write(user_input)

    # Générer la réponse via ChatOpenAI
    with st.chat_message("assistant"):
        logger.info("Processing...") 
        with st.spinner("Processing..."):
            response_obj = llm.generate([[user_msg]])  # generate prend une liste de listes de messages
            response_text = response_obj.generations[0][0].text
            logger.info("Finish - Final response generated") 
            st.write(response_text)
            # Ajouter la réponse AI à l'historique
            st.session_state.chat_history.append(AIMessage(content=response_text))
