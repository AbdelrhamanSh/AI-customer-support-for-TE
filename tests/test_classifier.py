
from backend.app.services.classifier import normalize
def test_normalize_arabic():
    assert normalize("أهلاً   بِك") == "اهلا بك"
