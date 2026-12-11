import ast, shutil, subprocess, tempfile, os
from html.parser import HTMLParser
LANGUAGES={"Python":"python","Java":"java","C":"c","C++":"cpp","JavaScript":"javascript","HTML":"html","CSS":"css","SQL":"sql"}
def result(status, diagnostic, suggestion):
    return {"status":status,"diagnostic":diagnostic,"suggestion":suggestion}
def analyze_code(language, code):
    if not code.strip(): return result("warning","No code provided.","Paste code and analyze again.")
    try:
        if language=="Python":
            try: ast.parse(code)
            except SyntaxError as e: return result("error",f"SyntaxError: {e.msg} (line {e.lineno}, column {e.offset})","Check brackets, colons, quotes, and indentation.")
            return result("success","No Python syntax error detected. Runtime was not executed.","Run in a trusted environment and add tests.")
        if language in ("C","C++","Java"):
            compiler={"C":"gcc","C++":"g++","Java":"javac"}[language]
            if not shutil.which(compiler): return result("warning",f"{compiler} not installed; check unavailable.",f"Install {compiler} and add it to PATH.")
            suffix={"C":".c","C++":".cpp","Java":".java"}[language]
            with tempfile.TemporaryDirectory() as td:
                filename="Main.java" if language=="Java" else "snippet"+suffix
                path=os.path.join(td,filename)
                with open(path,"w",encoding="utf-8") as f: f.write(code)
                cmd=[compiler,path] if language=="Java" else [compiler,"-fsyntax-only",path]
                p=subprocess.run(cmd,capture_output=True,text=True,timeout=8,cwd=td)
                output=(p.stderr or p.stdout).strip()
                if p.returncode: return result("error",output[:1800] or f"{compiler} compilation error.","Check compiler line/column hints, delimiters, declarations, and types.")
                return result("success",f"{compiler} syntax/compile check passed.","Compilation passed; add tests for runtime behavior.")
        if language=="JavaScript":
            if shutil.which("node"):
                p=subprocess.run(["node","--check"],input=code,capture_output=True,text=True,timeout=8)
                if p.returncode: return result("error",(p.stderr or p.stdout).strip()[:1800],"Check brackets, quotes, and syntax near the reported location.")
                return result("success","Node.js syntax check passed; runtime was not executed.","Run in trusted environment and test outputs.")
            if code.count("(")!=code.count(")") or code.count("{")!=code.count("}"): return result("error","Likely syntax issue: unbalanced delimiters.","Balance opening and closing delimiters.")
            return result("warning","Node.js unavailable; only delimiter check performed.","Install Node.js for more reliable checks.")
        if language=="HTML":
            class Checker(HTMLParser):
                void={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
                def __init__(self): super().__init__(); self.stack=[]; self.issue=None
                def handle_starttag(self,tag,attrs):
                    if tag not in self.void: self.stack.append(tag)
                def handle_endtag(self,tag):
                    if tag in self.void: return
                    if not self.stack or self.stack[-1]!=tag: self.issue=f"Unexpected closing tag </{tag}>; open tags: {self.stack[-5:]}"
                    else: self.stack.pop()
            parser=Checker(); parser.feed(code); parser.close()
            if parser.issue or parser.stack: return result("warning",parser.issue or f"Unclosed tags: {parser.stack[-5:]}","Nest and close tags correctly.")
            return result("success","Basic HTML tag nesting check passed.","Use full validator for standards/accessibility.")
        if language=="CSS":
            if code.count("{")!=code.count("}"): return result("error","CSS brace mismatch.","Close every CSS rule block.")
            return result("success","Basic CSS brace check passed.","Use a CSS linter for deeper checks.")
        if language=="SQL":
            import sqlite3
            try:
                conn=sqlite3.connect(":memory:")
                conn.execute("CREATE TABLE students (id INTEGER, name TEXT, age INTEGER)")
                conn.execute("EXPLAIN "+code); conn.close()
                return result("success","SQLite accepted query against demo students schema.","Check against your actual database schema.")
            except Exception as e: return result("error",f"SQL error: {e}","Check clauses, columns, and schema.")
    except subprocess.TimeoutExpired: return result("warning","Syntax check timed out.","Try a shorter snippet.")
    except Exception as e: return result("warning",f"Analyzer issue: {e}","Review input and retry.")
    return result("warning","Analyzer not implemented.","Choose a listed language.")
