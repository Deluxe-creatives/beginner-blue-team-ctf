"""Local-only defensive training apps. Run with Python 3.10+; no third-party dependencies."""

from contextlib import closing
import html
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

HOME = {
    "/supply": "Supply Desk",
    "/documents": "Document Desk",
    "/invoices": "Invoice Desk",
    "/staff": "Staff Portal",
    "/backups": "Old Backups",
    "/feedback": "Feedback Wall",
}
DOCUMENTS = {"welcome": "Welcome to the local Blue Team practice lab.\n"}
INVOICES = {
    "a4b6cc87-3ecd-4442-b28b-ada3adcf183c": ("alex", "Practice invoice: notebooks"),
    "d44f08b9-0850-4662-8f88-ae666752d5b7": ("sam", "Practice invoice: pencils"),
}
ROLES = {"alex": "member", "sam": "staff"}
CSP = "default-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"


def page(title, body):
    title = html.escape(title)
    return (f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{title}</title>"
            f"<main><p><a href='/'>Blue Team starter</a></p><h1>{title}</h1>{body}</main></html>")


def form(path, key, label):
    return (f"<form action='{path}' method='get'><label>{label} "
            f"<input name='{key}' maxlength='120'></label> <button>Submit</button></form>")


def search(term):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE supplies (name TEXT NOT NULL)")
        db.executemany("INSERT INTO supplies VALUES (?)", [("Notebook",), ("Pencil",), ("Folder",)])
        return [name for (name,) in db.execute(
            "SELECT name FROM supplies WHERE instr(lower(name), lower(?)) > 0 ORDER BY name", (term,)
        )]


def demo_views(path):
    return (f"<p>Practice views: <a href='{path}?as=alex'>Alex (member)</a> · "
            f"<a href='{path}?as=sam'>Sam (staff)</a></p>")


class LabServer(ThreadingHTTPServer):
    def __init__(self, address):
        if address[0] != "127.0.0.1":
            raise ValueError("The practice server must bind to 127.0.0.1")
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        # Don't retain query strings.
        pass

    def respond(self, status, body, content_type="text/html"):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def not_found(self):
        self.respond(404, page("Not found", "<p>No public resource matches this request.</p>"))

    def do_GET(self):
        if self.headers.get_all("Host") != [f"127.0.0.1:{self.server.server_port}"]:
            self.respond(400, page("Invalid host", "<p>Use the loopback URL printed at startup.</p>"))
            return
        try:
            if len(self.path) > 2048:
                raise ValueError("long request")
            path = urlsplit(self.path)
            params = parse_qs(path.query, keep_blank_values=True, max_num_fields=8)
            if any(len(values) != 1 or len(values[0]) > 120 for values in params.values()):
                raise ValueError("invalid query")
        except ValueError:
            self.respond(400, page("Invalid request", "<p>Use one short value per field.</p>"))
            return

        if path.path == "/":
            links = "".join(f"<li><a href='{url}'>{title}</a></li>" for url, title in HOME.items())
            self.respond(200, page("Six local practice apps", f"<ul>{links}</ul>"))
        elif path.path == "/supply":
            results = "".join(f"<li>{html.escape(name)}</li>" for name in search(params.get("q", [""])[0]))
            self.respond(200, page(HOME[path.path], form("/supply", "q", "Search supplies") + f"<ul>{results}</ul>"))
        elif path.path == "/documents":
            self.respond(200, page(HOME[path.path], "<p><a href='/documents/welcome'>Welcome document</a></p>"))
        elif path.path.startswith("/documents/"):
            document = DOCUMENTS.get(path.path.removeprefix("/documents/"))
            if document is None:
                self.not_found()
            else:
                self.respond(200, document, "text/plain")
        elif path.path == "/invoices" or path.path.startswith("/invoices/") or path.path == "/staff":
            default_view = "sam" if path.path == "/staff" else "alex"
            self.demo_access(path.path, params.get("as", [default_view])[0])
        elif path.path == "/backups":
            self.respond(200, page(HOME[path.path], "<p>Public maintenance status: normal. No archives are served here.</p>"))
        elif path.path == "/feedback":
            message = html.escape(params.get("message", [""])[0])
            self.respond(200, page(HOME[path.path], form("/feedback", "message", "Preview feedback") + f"<p>{message}</p>"))
        else:
            self.not_found()

    def demo_access(self, path, user):
        # This selects a synthetic demo identity, not a real login.
        if user not in ROLES:
            self.respond(400, page("Unknown practice view", "<p>Choose Alex or Sam.</p>"))
            return
        if path == "/staff":
            views = demo_views("/staff")
            if ROLES[user] != "staff":
                self.respond(403, page("Staff access required", "<p>This view does not have the staff role.</p>" + views))
            else:
                self.respond(200, page("Staff Portal", "<p>Practice staff dashboard.</p>" + views))
        elif path == "/invoices":
            links = "".join(f"<li><a href='/invoices/{key}?as={user}'>{html.escape(title)}</a></li>"
                            for key, (owner, title) in INVOICES.items() if owner == user)
            self.respond(200, page("Your invoices", demo_views("/invoices") + f"<ul>{links}</ul>"))
        else:
            invoice = INVOICES.get(path.removeprefix("/invoices/"))
            if invoice is None or invoice[0] != user:
                self.not_found()
            else:
                self.respond(200, page("Invoice details", f"<p>{html.escape(invoice[1])}</p>"))


if __name__ == "__main__":
    with LabServer(("127.0.0.1", 8765)) as server:
        print("Blue Team starter: http://127.0.0.1:8765", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
