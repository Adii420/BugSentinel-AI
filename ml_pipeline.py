from pathlib import Path
import joblib, mlflow, mlflow.sklearn
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
MODEL_PATH=Path("models/error_classifier.joblib")
DATA=[
("unexpected EOF missing closing bracket syntax","SyntaxError"),("invalid syntax missing colon","SyntaxError"),("compiler expected semicolon","SyntaxError"),("unbalanced parentheses braces quote","SyntaxError"),("invalid indentation","SyntaxError"),("missing semicolon expected token","SyntaxError"),
("name variable not defined undefined identifier","NameError"),("cannot find symbol undeclared variable","NameError"),("undefined reference function linker","NameError"),
("unsupported operand types string integer","TypeError"),("incompatible types cannot convert","TypeError"),("wrong type argument","TypeError"),
("invalid literal for int conversion","ValueError"),("list index out of range array bounds","IndexError"),("ArrayIndexOutOfBoundsException","IndexError"),("missing key dictionary map","KeyError"),
("NullPointerException null reference","NullReference"),("property of undefined javascript","NullReference"),
("SQL no such table column error near where","DatabaseError"),("database table not found","DatabaseError"),
("CSS brace mismatch curly","StyleError"),("style declaration parsing issue","StyleError"),("HTML unexpected closing unclosed tag","MarkupError"),
("compilation failed expected expression","CompileError"),("runtime error division by zero","RuntimeError"),
("no error syntax check passed","NoError"),("valid code accepted compiler","NoError"),("query parsed successfully","NoError"),("no syntax issue found","NoError"),
("unexpected token parsing error","SyntaxError"),("undefined variable referenced","NameError"),("type mismatch","TypeError")
]
def train_model():
    x=[a for a,b in DATA]; y=[b for a,b in DATA]
    model=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2))),("classifier",LogisticRegression(max_iter=1000,class_weight="balanced"))])
    # Fit on entire tiny seed corpus: avoids split/stratify errors for rare labels.
    model.fit(x,y); score=float(model.score(x,y))
    MODEL_PATH.parent.mkdir(parents=True,exist_ok=True); joblib.dump(model,MODEL_PATH)
    try:
        mlflow.set_experiment("BugSentinelAI")
        with mlflow.start_run():
            mlflow.log_param("algorithm","TF-IDF + LogisticRegression")
            mlflow.log_param("training_samples",len(x))
            mlflow.log_metric("training_accuracy_demo_only",score)
            mlflow.sklearn.log_model(model,"error_classifier")
    except Exception: pass
    return f"Model trained and saved. Training score: {score:.1%} (demo-only, not a test/generalization metric)."
def load_model():
    if not MODEL_PATH.exists(): train_model()
    return joblib.load(MODEL_PATH)
def predict_error_category(text):
    model=load_model(); prediction=model.predict([text])[0]
    try: confidence=float(max(model.predict_proba([text])[0]))
    except Exception: confidence=0.0
    return prediction,confidence
