from pathlib import Path
from datetime import datetime
import pandas as pd
LOG=Path("data/prediction_logs.csv")
COLS=["timestamp","language","status","category","diagnostic"]
def log_prediction(language,status,category,diagnostic):
    LOG.parent.mkdir(parents=True,exist_ok=True)
    row={"timestamp":datetime.now().isoformat(timespec="seconds"),"language":language,"status":status,"category":category,"diagnostic":str(diagnostic)[:500]}
    pd.DataFrame([row],columns=COLS).to_csv(LOG,mode="a",header=not LOG.exists(),index=False)
def read_logs():
    if not LOG.exists(): return pd.DataFrame(columns=COLS)
    try: return pd.read_csv(LOG)
    except (pd.errors.ParserError,OSError,UnicodeDecodeError): return pd.DataFrame(columns=COLS)
def metrics_summary(df):
    total=len(df); issues=int((df["status"]=="error").sum()) if total else 0
    return {"total":total,"issues":issues,"issue_rate":issues/total if total else 0.0}
