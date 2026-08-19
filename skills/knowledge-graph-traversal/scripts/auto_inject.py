"""
自动上下文注入 — 借鉴 deja-vu SessionStart hook 设计
纯知识库搜索版本，不依赖 Hermes 内部 DB。

用法（在 Hermes 会话中通过 terminal 调用）:
  python D:/Hermes/scripts/auto_inject.py "用户的第一条消息关键词"
  
输出: 相关知识库文档路径和摘要
"""
import os, sys, re, math
from collections import defaultdict

KB_DIR = r"D:\Hermes\knowledge-base"

def tokenize(text):
    """简单中文分词 - 2-gram + 单字"""
    text = re.sub(r'[a-zA-Z0-9]+', lambda m: f' {m.group()} ', text)
    chars = list(text)
    tokens = []
    for i, c in enumerate(chars):
        if '\u4e00' <= c <= '\u9fff' or c.isalnum():
            tokens.append(c)
        if i > 0 and '\u4e00' <= chars[i-1] <= '\u9fff' and '\u4e00' <= c <= '\u9fff':
            tokens.append(chars[i-1] + c)
    return [t.lower() for t in tokens if len(t.strip()) > 1 or t.isalnum()]

def build_index():
    """构建 TF-IDF 索引"""
    docs = {}
    df = defaultdict(int)
    
    for root, dirs, files in os.walk(KB_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            if not f.endswith(".md"):
                continue
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, KB_DIR).replace("\\", "/")
            try:
                with open(fp, "r", encoding="utf-8") as fh:
                    content = fh.read()
            except:
                continue
            
            tokens = tokenize(content)
            tf = defaultdict(int)
            for t in tokens:
                tf[t] += 1
            
            max_tf = max(tf.values()) if tf else 1
            tfidf = {}
            for t, count in tf.items():
                tfidf[t] = count / max_tf
            
            for t in set(tokens):
                df[t] += 1
            
            title = rel
            for line in content.split("\n"):
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            
            docs[rel] = {
                "tfidf": tfidf,
                "title": title,
                "char_count": len(content),
                "path": rel,
            }
    
    N = len(docs)
    for doc in docs.values():
        for t in doc["tfidf"]:
            idf = math.log((N + 1) / (df[t] + 1)) + 1
            doc["tfidf"][t] *= idf
    
    return docs

def search(query, docs, top_n=5):
    """余弦相似度搜索"""
    query_tokens = tokenize(query)
    if not query_tokens:
        return []
    
    qt = defaultdict(int)
    for t in query_tokens:
        qt[t] += 1
    max_qt = max(qt.values())
    for t in qt:
        qt[t] /= max_qt
    
    scores = {}
    for path, doc in docs.items():
        dot = 0
        for t, w in qt.items():
            if t in doc["tfidf"]:
                dot += w * doc["tfidf"][t]
        
        qnorm = math.sqrt(sum(w*w for w in qt.values()))
        dnorm = math.sqrt(sum(w*w for w in doc["tfidf"].values()))
        
        if qnorm > 0 and dnorm > 0:
            scores[path] = dot / (qnorm * dnorm)
        else:
            scores[path] = 0
    
    return [(path, score, docs[path]) for path, score in sorted(scores.items(), key=lambda x: -x[1])[:top_n] if score > 0.05]

def extract_wikilinks(content):
    """从文档中提取 wikilinks"""
    return list(set(re.findall(r'\[\[([^\]]+)\]\]', content)))

if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "Agent 记忆"
    
    docs = build_index()
    results = search(query, docs, top_n=3)
    
    print(f"## 自动上下文注入: {query}\n")
    
    for path, score, doc in results:
        print(f"- **{doc['title']}** (相关度: {score:.2f}) -> `{path}`")
    
    if results:
        top_path = os.path.join(KB_DIR, results[0][0])
        try:
            with open(top_path, "r", encoding="utf-8") as f:
                links = extract_wikilinks(f.read())
            if links:
                seen = set()
                print(f"\n### 关联节点")
                for link in links[:8]:
                    if link not in seen:
                        seen.add(link)
                        print(f"- [[{link}]]")
        except:
            pass
