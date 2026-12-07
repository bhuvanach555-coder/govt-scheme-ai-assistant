import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

# Explicit path tho .env load chesthunnam
load_dotenv(dotenv_path=".env")

DB_DIR = "chroma_db"

PROMPT_TEMPLATE = """
You are a helpful Government Scheme Assistant. Answer the citizen's query based strictly on the retrieved scheme details below.

Context:
{context}

User Question: {question}

Response Guidelines:
1. Provide a direct, structured answer:
   - Scheme Name
   - Benefits
   - Key Eligibility Criteria
   - Required Documents
   - Official Application Link
2. If the user asks in Telugu, respond in Telugu. If in English, respond in English.
3. If no matching scheme exists in the context, clearly tell them that no relevant scheme was found.

Answer:
"""

class SchemeAssistant:
    def __init__(self):
        gemini_key = os.getenv("GEMINI_API_KEY")
        if not gemini_key:
            raise ValueError(".env file lo GEMINI_API_KEY sarigga save avvaledu. Check cheyandi!")

        print("1. Loading Vector Database...")
        embedding_fn = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_db = Chroma(persist_directory=DB_DIR, embedding_function=embedding_fn)
        self.retriever = self.vector_db.as_retriever(search_kwargs={"k": 2})

        print("2. Connecting to Google Gemini API...")
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            temperature=0.2,
           google_api_key=gemini_key
        )

        self.prompt = PromptTemplate(
            template=PROMPT_TEMPLATE,
            input_variables=["context", "question"]
        )

    def ask(self, user_question: str) -> str:
        print("3. Retrieving matching schemes...")
        docs = self.retriever.invoke(user_question)
        context = "\n\n---\n\n".join([d.page_content for d in docs])

        print("4. Generating answer from Gemini AI...")
        chain = self.prompt | self.llm
        response = chain.invoke({"context": context, "question": user_question})
        content = response.content
        if isinstance(content, list) and len(content) > 0:
            if isinstance(content[0], dict) and "text" in content[0]:
                return content[0]["text"]
            return str(content[0])
        return str(content)

if __name__ == "__main__":
    bot = SchemeAssistant()
    
    question = "I want a loan for starting my small business without any property mortgage. Which scheme is suitable?"
    print(f"\nUser Query: {question}\n")
    print("--- AI Generated Answer ---")
    result = bot.ask(question)
    print(result)
