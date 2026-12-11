import streamlit as st
from pathlib import Path
from detector import analyze_code, LANGUAGES
from ml_pipeline import predict_error_category, train_model
from monitoring import log_prediction, read_logs, metrics_summary

st.set_page_config(page_title="BugSentinel AI", page_icon="🛡️", layout="wide")
st.title("🛡️ BugSentinel AI")
st.caption("Universal Code Error Detection • Static checks + ML classification + MLOps tracking")
if not Path("models/error_classifier.joblib").exists():
    with st.spinner("Preparing starter ML classifier..."): train_model()

with st.sidebar:
    st.header("Project Controls")
    language = st.selectbox("Programming language", list(LANGUAGES.keys()))
    st.divider()
    st.write("Analyze → Classify → Log → Train → Monitor")

examples = {
"Python": 'print("Hello"',
"Java": 'public class Main { public static void main(String[] args) { System.out.println("Hello") } }',
"C": '#include <stdio.h>\nint main(void) { printf("Hello") return 0; }',
"C++": '#include <iostream>\nint main() { std::cout << "Hello" return 0; }',
"JavaScript": 'const greeting = "Hello";\nconsole.log(greeting',
"HTML": '<html><body><h1>Hello</body></html>',
"CSS": 'h1 { color: red;',
"SQL": 'SELECT name FROM students WHERE;'
}
analyzer, monitoring, training = st.tabs(["🔎 Code Analyzer", "📊 Monitoring", "⚙️ Model Training"])
with analyzer:
    code = st.text_area("Paste your code", value=examples.get(language, ""), height=250)
    st.caption("Static/syntax checks only; code is not executed. Compiler checks need local tools installed.")
    if st.button("Analyze Code", type="primary"):
        result = analyze_code(language, code)
        category, confidence = predict_error_category(result["diagnostic"])
        if result["status"] == "error": st.error("Potential issue detected")
        elif result["status"] == "warning": st.warning("Check completed with a limitation")
        else: st.success("No issue detected by available check")
        st.subheader(result["diagnostic"])
        st.write(f"**ML category:** {category} · **Model confidence:** {confidence:.0%}")
        st.write("**Suggested next step:**", result["suggestion"])
        log_prediction(language, result["status"], category, result["diagnostic"])
with monitoring:
    logs = read_logs()
    st.subheader("Prediction Monitoring")
    if logs.empty: st.info("No predictions logged yet. Analyze code first.")
    else:
        summary = metrics_summary(logs)
        c1,c2,c3 = st.columns(3)
        c1.metric("Total checks",summary["total"])
        c2.metric("Potential issues",summary["issues"])
        c3.metric("Issue rate",f'{summary["issue_rate"]:.1%}')
        st.bar_chart(logs["category"].value_counts())
        st.dataframe(logs.tail(30),use_container_width=True)
        st.download_button("Download logs CSV",logs.to_csv(index=False),"bugsentinel_logs.csv","text/csv")
with training:
    st.subheader("ML classifier lifecycle")
    st.write("Classifier maps diagnostic text to broad categories. Diagnostics are produced by language analyzers.")
    if st.button("Train / Retrain classifier",type="primary"):
        with st.spinner("Training and logging experiment..."): message=train_model()
        st.success(message)
    st.info("Optional: run `mlflow ui` in another terminal to view experiment history.")
