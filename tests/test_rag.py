
from backend.app.services.rag import retriever
def test_rag():
    results=retriever.search("internet is very slow")
    assert results
