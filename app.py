import os
import re
import time
import shutil
import threading
import joblib
import pandas as pd
import gradio as gr
from train import preprocess_text

model = joblib.load("phishing_model.joblib")
vectorizer = joblib.load("tfidf_vectorizer.joblib")

INCOMING_DIR = "incoming_messages"
PROCESSED_DIR = "processed_messages"
RESULTS_DIR = "results"
os.makedirs(INCOMING_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

HISTORY = []
SUSPICIOUS_TERMS = [
    "verify", "account", "blocked", "suspended", "kyc", "urgent",
    "click", "password", "bank", "prize", "won", "payment", "parcel", "http", "www"
]
TRUSTED_SENDERS = (
    "@google.com",
    "@accounts.google.com",
    "no-reply@google.com",
    "noreply-accounts@google.com",
)
HIGH_RISK_TERMS = {
    "password", "kyc", "prize", "won", "parcel", "blocked", "suspended", "urgent"
}


def detect_patterns(message: str) -> str:
    lower_msg = message.lower()
    found = [term for term in SUSPICIOUS_TERMS if re.search(rf"\b{re.escape(term)}\b", lower_msg)]
    return ", ".join(found) if found else "None highlighted"


def is_trusted_sender(message: str) -> bool:
    lower_msg = message.lower()
    return any(sender in lower_msg for sender in TRUSTED_SENDERS)


def analyze_message(message: str):
    if not message or not message.strip():
        return "Enter or drop a message.", "", "", pd.DataFrame(HISTORY)

    cleaned = preprocess_text(message)
    vec = vectorizer.transform([cleaned])
    raw_pred = str(model.predict(vec)[0]).strip().lower()
    model_says_phishing = raw_pred in {"1", "phishing", "spam", "true"}

    patterns_str = detect_patterns(message)
    found_terms = set() if patterns_str == "None highlighted" else {t.strip() for t in patterns_str.split(",")}

    if is_trusted_sender(message) and not (found_terms & HIGH_RISK_TERMS):
        is_phishing = False
    else:
        is_phishing = (
            (model_says_phishing and len(found_terms) >= 2)
            or (len(found_terms & HIGH_RISK_TERMS) >= 2)
        )

    label = "Phishing" if is_phishing else "Legitimate"
    alert = (
        "⚠️ ALERT: Potential phishing message detected! Do not click links, share credentials, or reply."
        if is_phishing
        else "✅ Marked as Safe (Legitimate)."
    )

    HISTORY.insert(0, {
        "Message": message.strip(),
        "Classification": label,
        "Patterns": patterns_str,
    })

    return label, alert, patterns_str, pd.DataFrame(HISTORY)


def write_result_file(source_filename: str, label: str, patterns: str):
    base_name = os.path.splitext(source_filename)[0]
    result_path = os.path.join(RESULTS_DIR, f"{base_name}_result.txt")
    with open(result_path, "w", encoding="utf-8") as rf:
        rf.write(f"VERDICT: {label}\n")
        rf.write(f"PATTERNS: {patterns}\n")


def watch_folder_loop():
    while True:
        for fname in sorted(os.listdir(INCOMING_DIR)):
            fpath = os.path.join(INCOMING_DIR, fname)
            if os.path.isfile(fpath) and fname.lower().endswith(".txt"):
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read().strip()
                if content:
                    label, _, patterns, _ = analyze_message(content)
                    write_result_file(fname, label, patterns)
                shutil.move(fpath, os.path.join(PROCESSED_DIR, fname))
        time.sleep(2)


threading.Thread(target=watch_folder_loop, daemon=True).start()


def refresh_table():
    return pd.DataFrame(HISTORY, columns=["Message", "Classification", "Patterns"])


with gr.Blocks(title="AI-Powered Phishing Message Detector") as demo:
    gr.Markdown("# AI-Powered Phishing Message Detector")
    gr.Markdown("Drop `.txt` messages into `incoming_messages/` for automatic retrieval or paste a message below.")

    msg_input = gr.Textbox(
        label="Incoming Message",
        placeholder="Paste SMS/email text here...",
        lines=3,
    )
    with gr.Row():
        check_btn = gr.Button("Analyze Message")
        refresh_btn = gr.Button("Refresh Auto-Detected Messages")

    with gr.Row():
        classification_out = gr.Textbox(label="Classification Result", interactive=False)
        patterns_out = gr.Textbox(label="Detected Patterns", interactive=False)

    alert_out = gr.Textbox(label="Real-Time Warning / Status", interactive=False)
    history_table = gr.Dataframe(
        headers=["Message", "Classification", "Patterns"],
        label="Detected Messages",
        interactive=False,
    )

    check_btn.click(
        fn=analyze_message,
        inputs=msg_input,
        outputs=[classification_out, alert_out, patterns_out, history_table],
    )
    refresh_btn.click(fn=refresh_table, outputs=history_table)

if __name__ == "__main__":
    demo.launch()