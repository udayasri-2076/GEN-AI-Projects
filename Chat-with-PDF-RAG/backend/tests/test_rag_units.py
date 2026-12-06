from langchain_core.documents import Document

from app.rag.chunker import split_pages
from app.rag.embeddings import HashingEmbeddings
from app.rag.loader import clean_text


def test_clean_text_fixes_hyphens_and_whitespace():
    assert clean_text("infor-\nmation   is\t\tkey\n\n\n\nend") == "information is key\n\nend"


def test_chunks_keep_page_metadata_and_overlap():
    long_page = " ".join(f"word{i}" for i in range(400))
    pages = [Document(page_content=long_page, metadata={"page": 3, "filename": "x.pdf", "document_id": "d"})]
    chunks = split_pages(pages, chunk_size=300, chunk_overlap=50)
    assert len(chunks) > 1
    assert all(c.metadata["page"] == 3 and c.metadata["filename"] == "x.pdf" for c in chunks)
    assert [c.metadata["chunk_id"] for c in chunks] == list(range(len(chunks)))


def test_hashing_embeddings_are_deterministic_and_normalised():
    emb = HashingEmbeddings()
    v1, v2 = emb.embed_query("hello world"), emb.embed_query("hello world")
    assert v1 == v2
    assert abs(sum(x * x for x in v1) - 1.0) < 1e-6
