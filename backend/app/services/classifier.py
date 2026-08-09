
from pathlib import Path
import re, unicodedata, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from ..config import DATA_DIR, MODEL_DIR, CONFIDENCE_THRESHOLD

MODEL_PATH = MODEL_DIR / "complaint_classifier.joblib"
DATASET = DATA_DIR / "mock_complaints_30000.csv"

def normalize(text):
    text = unicodedata.normalize("NFKC", str(text or "")).lower()
    text = re.sub(r"[\u0617-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]", "", text)
    text = text.replace("أ","ا").replace("إ","ا").replace("آ","ا")
    return re.sub(r"\s+"," ",text).strip()

def build_model():
    features = FeatureUnion([
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1,2), sublinear_tf=True, max_features=60000)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3,5), sublinear_tf=True, max_features=60000))
    ])
    return Pipeline([("features", features), ("classifier", LogisticRegression(max_iter=1200, class_weight="balanced"))])

def train():
    df = pd.read_csv(DATASET)
    x_train,x_test,y_train,y_test=train_test_split(
        df.ticket_text.fillna("").map(normalize),df.category,test_size=.2,
        random_state=42,stratify=df.category
    )
    model=build_model(); model.fit(x_train,y_train)
    acc=accuracy_score(y_test,model.predict(x_test))
    MODEL_DIR.mkdir(exist_ok=True); joblib.dump(model,MODEL_PATH)
    return acc

def get_model():
    if not MODEL_PATH.exists(): train()
    return joblib.load(MODEL_PATH)

def predict(text):
    model=get_model()
    probs=model.predict_proba([normalize(text)])[0]
    classes=model.classes_
    i=probs.argmax()
    return classes[i], float(probs[i]), {str(c):float(p) for c,p in zip(classes,probs)}
