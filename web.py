"""Local browser interface for Hotel Policy Search Assistant."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit

from search import PolicySearch, load_data

engine = PolicySearch(load_data("policies.json"))
hotels = {p["hotel"]: p["hotel"].title() + " Hotel" for p in engine.policies}
methods = {"tfidf": "TF-IDF cosine similarity", "keyword": "Keyword matching"}
template = Template(Path(__file__).with_name("server-template.txt").read_text(encoding="utf-8"))


def options(choices, current):
    return "".join(
        f'<option value="{escape(key)}"{" selected" if key == current else ""}>{escape(label)}</option>'
        for key, label in choices.items()
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path != "/":
            self.send_error(404)
            return
        params = parse_qs(request.query)
        hotel = params.get("hotel", [next(iter(hotels))])[0]
        method = params.get("method", ["tfidf"])[0]
        question = params.get("q", [""])[0].strip()
        if hotel not in hotels or method not in methods:
            self.send_error(400, "Unknown hotel or retrieval method")
            return
        results = ""
        if question:
            matches = engine.search(hotel, question, method)
            results = f'<h2>Search results</h2><p>{escape(hotels[hotel])} · {escape(methods[method])}</p>'
            for policy, score in matches:
                results += (f'<article><small>Relevance score {score:.3f}</small>'
                            f'<h3>{escape(policy["title"])}</h3><p>{escape(policy["text"])}</p></article>')
            if not matches:
                results += "<article>No matching passage. Try a term such as parking or breakfast.</article>"
        page = template.substitute(hotels=options(hotels, hotel), methods=options(methods, method),
                                   question=escape(question if request.query else "How much is parking?"), results=results).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--open", action="store_true", help="Open the local site in a browser")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Open http://127.0.0.1:{server.server_port} in your browser. Press Ctrl+C to stop.", flush=True)
        if args.open:
            import webbrowser
            webbrowser.open(f"http://127.0.0.1:{server.server_port}/")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
