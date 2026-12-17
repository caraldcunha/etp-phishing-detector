import re
import joblib
import nltk
import pandas as pd
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)

STOP_WORDS = set(stopwords.words("english"))
LEMMATIZER = WordNetLemmatizer()


def preprocess_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", " url ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = word_tokenize(text)
    cleaned = [
        LEMMATIZER.lemmatize(tok)
        for tok in tokens
        if tok not in STOP_WORDS and len(tok) > 1
    ]
    return " ".join(cleaned)


def main():
    df = pd.read_csv("messages.csv").dropna(subset=["message", "label"])
    df["clean_text"] = df["message"].apply(preprocess_text)

    if len(df) >= 10:
        X_train, X_test, y_train, y_test = train_test_split(
            df["clean_text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
        )
    else:
        X_train, y_train = df["clean_text"], df["label"]
        X_test, y_test = df["clean_text"], df["label"]

    vectorizer = TfidfVectorizer(max_features=5000)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = LogisticRegression(max_iter=1000)
    model.fit(X_train_vec, y_train)

    preds = model.predict(X_test_vec)
    print(f"Accuracy: {accuracy_score(y_test, preds):.4f}")

    joblib.dump(model, "phishing_model.joblib")
    joblib.dump(vectorizer, "tfidf_vectorizer.joblib")
    print("Saved phishing_model.joblib and tfidf_vectorizer.joblib")


if __name__ == "__main__":
    main()