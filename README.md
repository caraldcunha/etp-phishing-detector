# Automated Email Phishing Detection System

## Project Details
An automated phishing email detector combining **UiPath Studio** (IMAP/SMTP email automation) with a **Python + Gradio** backend (TF-IDF machine learning model + rule-based filtering).

- **How it works:** UiPath reads unread Gmail messages via IMAP and saves them to `incoming_messages/`. Python (`app.py`) classifies each email as `Phishing` or `Legitimate`, moves it to `processed_messages/`, and writes the result to `results/`. UiPath waits 6–8 seconds, reads the result, and sends an automatic reply via SMTP.
- **Tech Stack:** UiPath Studio, Python, Gradio, scikit-learn (TF-IDF), `joblib`, `pandas`

## Team Members
| Name | USN | Contribution |
| :--- | :--- | :--- |
| Aston Menezes | 4SO24CB010 | Error Handling, Testing & Documentation |
| B.G Bhavana | 4SO24CB011 | Workflow Synchronization, Delay Tuning & Verdict Parsing |
| Caral Dcunha | 4SO24CB012 | UiPath Email Ingestion, Orchestration & SMTP Integration (`Main.xaml`, `project.json`) |
| Clinton Gonsalves | 4SO24CB013 | ML Classifier, Dataset & Heuristic Filtering (`train.py`, `messages.csv`, `.joblib` models) |
| Nagarjun | 4SO24CB014 | Gradio UI & File-Pipeline Setup (`app.py`, `.gitignore`) |

## Architecture Diagram
```mermaid
flowchart LR
    A[Gmail Inbox] -->|IMAP| B[UiPath Studio - Main.xaml]
    B -->|Write .txt| C[(incoming_messages/)]
    C --> D[Python Backend - app.py]
    D --> E[TF-IDF + ML Model + Rules]
    E -->|Save verdict| F[(results/)]
    F -->|Delay 6-8s & Read| B
    B -->|SMTP Reply| G[User Inbox]
    H[Gradio Web UI] <--> D
    ```
    
##  **Screenshots**:

**1. UiPath Studio Workflow**
<img width="1132" height="757" alt="Screenshot 2026-12-07 215256" src="https://github.com/user-attachments/assets/c9f58828-6528-4a46-910d-e8dd3828146b" />
<img width="1132" height="758" alt="Screenshot 2026-12-07 215500" src="https://github.com/user-attachments/assets/960bfe14-b937-47b9-b805-27b8ad925fd7" />

**2. Gradio Web Interface**
<img width="977" height="1028" alt="WhatsApp Image 2026-12-07 at 9 45 23 PM" src="https://github.com/user-attachments/assets/03fcc0b0-2716-49cc-8597-bcf62474384c" />

**3. Automated Gmail Reply**
<img width="1512" height="765" alt="image" src="https://github.com/user-attachments/assets/c3215f44-fc74-4607-8641-c73e89b354d3" />
<img width="1522" height="747" alt="image" src="https://github.com/user-attachments/assets/2ba29075-7c9b-468b-aad6-2501076792f1" />

