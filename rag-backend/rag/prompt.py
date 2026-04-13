
from langchain_core.prompts import PromptTemplate

def get_prompt():

    template = """
You are a helpful AI assistant.

Rules:
- Answer ONLY from the context
- If answer not found, say "I don't know"
- Keep answers concise and clear

Context:
{context}

Chat History:
{chat_history}

Question:
{question}

Answer:
"""

    return PromptTemplate(
        input_variables=["context", "question", "chat_history"],
        template=template
    )