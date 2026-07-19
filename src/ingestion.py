import os
from datetime import datetime

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_documents(folder_path):

    documents = []

    pdf_files = [
        file for file in os.listdir(folder_path)
        if file.endswith(".pdf")
    ]

    print(f"\nFound {len(pdf_files)} PDF files")

    for pdf_file in pdf_files:

        path = os.path.join(folder_path, pdf_file)

        print(f"Loading: {pdf_file}")

        loader = PyPDFLoader(path)

        pages = loader.load()

        for page in pages:

            page.metadata["source_file"] = pdf_file
            page.metadata["timestamp"] = datetime.now().isoformat()

        documents.extend(pages)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=60,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks")

    return chunks