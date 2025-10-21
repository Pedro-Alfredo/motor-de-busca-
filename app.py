
from flask import Flask, request, render_template
from whoosh.index import create_in, open_dir
from whoosh.fields import Schema, TEXT, ID
from whoosh.qparser import MultifieldParser
import os
from crawler import crawl_site

app = Flask(__name__)

# Schema Whoosh
schema = Schema(url=ID(stored=True), content=TEXT(stored=True))

if not os.path.exists("indexdir"):
    os.mkdir("indexdir")
    ix = create_in("indexdir", schema)
else:
    ix = open_dir("indexdir")

# Indexar múltiplas páginas
def index_pages(pages):
    writer = ix.writer()
    for url, text in pages.items():
        writer.update_document(url=url, content=text)
    writer.commit()

@app.route("/", methods=["GET", "POST"])
def home():
    results = []
    if request.method == "POST":
        query = request.form.get("query")
        with ix.searcher() as searcher:
            parser = MultifieldParser(["content"], schema=ix.schema)
            q = parser.parse(query)
            search_results = searcher.search(q, limit=10)
            for r in search_results:
                results.append({"url": r['url'], "snippet": r['content'][:200]})
    return render_template("index.html", results=results)

@app.route("/add", methods=["POST"])
def add_page():
    start_url = request.form.get("url")
    max_pages = int(request.form.get("max_pages", 10))
    pages = crawl_site(start_url, max_pages=max_pages)
    index_pages(pages)
    return f"{len(pages)} páginas indexadas a partir de {start_url}."

if __name__ == "__main__":
    app.run(debug=True)
