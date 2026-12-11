# BugSentinel AI — Universal Code Error Detection
Competition prototype with multi-language static checks, ML diagnostic classifier, Streamlit UI, prediction logging, retraining button, and optional MLflow.

## Checks
- Python: AST syntax parsing (does not execute pasted code)
- Java: javac check (JDK required)
- C: gcc -fsyntax-only (GCC required)
- C++: g++ -fsyntax-only (G++ required)
- JavaScript: node --check (Node.js required)
- HTML: basic tag nesting
- CSS: brace balance
- SQL: SQLite EXPLAIN against a sample students table

Compiler tools must be installed and on PATH. SQL check uses a demo schema. Seed ML dataset is small and illustrative; training score is demo-only, not a meaningful test accuracy.

## Run on Windows in VS Code
1. Install Python 3.10+.
2. Extract ZIP and open folder in VS Code.
3. Terminal commands:
   ```powershell
   python -m venv .venv
   .venv\\Scripts\\activate
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Browser should open the local Streamlit URL (usually localhost:8501).

## Optional MLflow UI
In another terminal:
```powershell
mlflow ui
```
Open localhost:5000.

## Demo
Try Python `print("Hello"`; JavaScript `console.log("hi"` with Node; SQL `SELECT name FROM students WHERE;`. Show monitoring and retrain tabs.
