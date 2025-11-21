from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_text_splitters import TokenTextSplitter 

# Convert into langchain documents
def get_docs(file_path):
    loader = PDFPlumberLoader(file_path)
    docs = loader.load()
    return docs

# Chunk documents recursively first and the token-wise.
def recursive_chunking(docs):
    recursive = RecursiveCharacterTextSplitter(
        chunk_size = 2000,
        chunk_overlap = 200, 
        separators = ["\n\n", "\n", " ", ""]  # hierarchy of separators while splitting
    )

    chunks = recursive.split_documents(docs) # set recursive splitter as primary chunking strategy
    return chunks 

def token_chunking(docs):
    token_splitter = TokenTextSplitter(
        chunk_size = 500,
        chunk_overlap = 50                  
    )

    chunks = token_splitter.split_documents(docs)
    return chunks 

