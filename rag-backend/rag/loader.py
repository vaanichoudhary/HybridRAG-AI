from langchain_community.document_loaders import TextLoader, PyPDFLoader, CSVLoader

def load_docs(file_path: str):
    if file_path.endswith('txt'):
        loader = TextLoader(file_path)

    elif file_path.endswith('pdf'):
        loader = PyPDFLoader(file_path)

    elif file_path.endswith('csv'):
        loader = CSVLoader(file_path)

    else:
        raise ValueError("Unsupported file type.")

    docs = loader.load()

    for doc in docs:
        doc.metadata["source"] = file_path
        doc.metadata["file_type"] = file_path.split(".")[-1]

    return docs