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

Question:
{question}

Answer:
"""

    return PromptTemplate(
        input_variables=["context", "question"],
        template=template
    )
