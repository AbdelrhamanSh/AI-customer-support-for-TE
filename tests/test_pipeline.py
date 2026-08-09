
from app.services.text import clean_text, mask_pii, features
from app.services.classifier import load_data, build_model
from app.services.rag import retrieve

def test_cleaning():
    x=clean_text("أهلاً!! Email test@example.com https://example.com")
    assert "اهلا" in x
    assert "email" in x.lower()

def test_pii_masking():
    x=mask_pii("Call 01012345678 or test@example.com")
    assert "[PHONE]" in x and "[EMAIL]" in x

def test_data_features():
    df=load_data()
    assert len(df)>=10000
    assert "Cleaned_Text" in df.columns
    assert {"TICKET_TEXT","CATEGORY","CHANNEL"}.issubset(df.columns)

def test_small_model():
    df=load_data().sample(1200,random_state=42)
    m=build_model(); m.fit(df.Cleaned_Text,df.CATEGORY)
    assert m.predict(["internet is very slow"])[0]

def test_rag():
    results=retrieve("my home internet is very slow")
    assert results
