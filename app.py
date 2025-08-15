import streamlit as st
import pathlib as path
from  langchain.agents import create_sql_agent
from langchain.agents.agent_types import AgentType
from langchain.sql_database import SQLDatabase
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from langchain.callbacks import StreamlitCallbackHandler
from sqlalchemy import create_engine
from langchain_groq import ChatGroq
import sqlite3
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(page_title="SQL Agent", page_icon=":guardsman:", layout="wide")
st.title("SQL Agent")

LOCAL_DB = 'USE_LOCAL_DB'
MY_SQL_DB = 'USE_MY_SQL_DB'

radio_choice = ["Use SQLite DB", "Connect to your MySQL DB"]

selected_db = st.sidebar.radio("Select Database", radio_choice)

if selected_db == radio_choice[1]:
    MySQL_url = MY_SQL_DB
    MySQL_host = st.sidebar.text_input("Provide MySQL Host")
    MySQL_user = st.sidebar.text_input("MySQL User")
    MySQL_password = st.sidebar.text_input("MySQL Password", type="password")
    MySQL_name = st.sidebar.text_input("MySQL Database Name")
else:
    MySQL_url = LOCAL_DB

api_key = st.sidebar.text_input("Groq API Key", type="password")

if not MySQL_url:
    st.error("Please select a database to proceed.")

if not api_key:
    st.error("Please provide your Groq API Key to proceed.")

if api_key and MySQL_url:
    llm = ChatGroq(model_name="llama3-8b-8192", groq_api_key=api_key, streaming=True)
    @st.cache_resource(ttl="2h")
    def configure_db(MySQL_url, MySQL_host=None, MySQL_user=None, MySQL_password=None, MySQL_name=None):
        if MySQL_url == LOCAL_DB:
            MySQL_path = (path.Path(__file__).parent/"student.db").absolute()
            creator = lambda: sqlite3.connect(f"file:{MySQL_path}?mode=ro", uri=True)
            return SQLDatabase(create_engine('sqlite:///', creator=creator))
        elif MySQL_url == MY_SQL_DB:
            if not all([MySQL_host, MySQL_user, MySQL_password, MySQL_name]):
                st.error("Please provide all MySQL connection details.")
                return None
            return SQLDatabase(create_engine(f"mysql+mysqlconnector://{MySQL_user}:{MySQL_password}@{MySQL_host}/{MySQL_name}"))
        

    if MySQL_url == LOCAL_DB:
        db = configure_db(MySQL_url)
    else:
        db = configure_db(MySQL_url, MySQL_host, MySQL_user, MySQL_password, MySQL_name)

    toolkit = SQLDatabaseToolkit(db=db, llm=llm)

    agent = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        handle_parsing_errors=True
    )

    if "messages" not in st.session_state or st.sidebar.button("Clear message history"):
        st.session_state["messages"] = [{"role": "assistant", "content": "How can I assist you with your SQL queries?"}]

    for message in st.session_state["messages"]:
        st.chat_message(message["role"]).write(message["content"])

    user_query = st.chat_input(placeholder="Ask a question about the database...")

    if user_query:
        st.session_state.messages.append({"role": "user", "content": user_query})
        st.chat_message("user").write(user_query)

        with st.chat_message("assistant"):
            streamlit_callback = StreamlitCallbackHandler(st.container())
            response = agent.run(user_query, callbacks=[streamlit_callback])
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.chat_message("assistant").write(response)