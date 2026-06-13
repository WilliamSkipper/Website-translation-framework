from http.server import HTTPServer, BaseHTTPRequestHandler
import os
import mimetypes
import socket
import re
from googletrans import Translator
from bs4 import BeautifulSoup, NavigableString, Comment
import json

# File locations
PAGES_DIR = "pages"
CSS_DIR = "css"
JS_DIR = "js"
CACHE_FILE = "translation_cache.json"

translator = Translator()
translations_cache = {}

#  Sitemap config 
# All routable pages on the site (path → human-readable title)
SITE_PAGES = {
    "/":              "Home",
    "/olympic_games": "Olympic Games",
    "/how_to_make_money_with_crypto": "How To Make Money With Crypto",
    "/how_to_make_money_with_gold": "How To Make Money With Gold",
    "/how_to_make_money_easily": "Easy Ways To Make Money"
    # "/admin":         "Admin Panel",
}

# All supported languages (BCP-47 code → display name)
SUPPORTED_LANGUAGES = {
    "en": "English",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "zh": "Chinese (Simplified)",
    "ja": "Japanese",
    "ko": "Korean",
    "ar": "Arabic",
    "nl": "Dutch",
    "pl": "Polish",
    "sv": "Swedish",
    "tr": "Turkish",
}
# 


# Load persistent cache
def load_cache():
    global translations_cache
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                translations_cache = json.load(f)
        except:
            translations_cache = {}

def save_cache():
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(translations_cache, f, ensure_ascii=False, indent=2)
    except:
        pass

load_cache()


class PageHandler(BaseHTTPRequestHandler):

    def _get_base_url(self):
        """
        Return the scheme + host exactly as the browser sees it,
        using the Host header from the incoming request.
        Falls back to the server's local IP if the header is absent.
        """
        host = self.headers.get("Host")
        if not host:
            ip = get_local_ip()
            host = f"{ip}:{self.server.server_address[1]}"
        return f"http://{host}"

    def do_GET(self):
        path = self.path
        lang = "en"

        if "?" in path:
            path, query = path.split("?", 1)
            if query.startswith("lang="):
                lang = query.split("=")[1]

        if path in ["/", "/index.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "index.html"), translate=False)
        elif path == "/api/sitemap":
            self.serve_sitemap_json()
        elif path == "/sitemap":
            self.serve_sitemap_page()
        elif path in ["/all", "/all.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "all.html"), translate=False)
        elif path in ["/olympic_games", "/olympic_games.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "olympic_games.html"), lang)
        elif path in ["/how_to_make_money_with_crypto", "/htmm_crypto.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "htmm_crypto.html"), lang)
        elif path in ["/how_to_make_money_with_gold", "/htmm_gold.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "htmm_gold.html"), lang)
        elif path in ["/how_to_make_money_easily", "/htmm_easily.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "htmm_easily.html"), lang)
        elif path in ["/admin", "/admin.html"]:
            self.serve_file(os.path.join(PAGES_DIR, "admin_panel.html"), lang)
        elif path.startswith("/css/") or path.startswith("/js/"):
            file_path = path.lstrip("/")
            self.serve_file(file_path, translate=False)
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<h1>404 - Page Not Found</h1>")

    def serve_sitemap_page(self):
        """Serve a plain HTML sitemap page for search engine crawling.
        Generated dynamically from SITE_PAGES and SUPPORTED_LANGUAGES — no HTML file needed."""
        lines = [
            "<!DOCTYPE html>",
            "<html lang=\"en\">",
            "<head>",
            "  <meta charset=\"UTF-8\" />",
            "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />",
            "  <title>Sitemap</title>",
            "  <meta name=\"description\" content=\"Full sitemap listing every page on this site in every supported language.\" />",
            "  <meta name=\"robots\" content=\"index, follow\" />",
            "</head>",
            "<body>",
            "<h1>Sitemap</h1>",
            "<p>Every page on this site, linked in all supported languages.</p>",
            "<hr />",
        ]

        for path, title in SITE_PAGES.items():
            lines.append(f"<h2>{title}</h2>")
            lines.append("<ul>")
            for code, name in SUPPORTED_LANGUAGES.items():
                url = f"{path}?lang={code}" if path == "/" else f"{path}?lang={code}"
                lines.append(f"  <li><a href=\"{url}\">{name}</a></li>")
            lines.append("</ul>")

        lines += ["</body>", "</html>"]

        data = "\n".join(lines).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def serve_sitemap_json(self):
        """Return SITE_PAGES and SUPPORTED_LANGUAGES as JSON for the /all page JS."""
        payload = json.dumps({
            "pages": SITE_PAGES,
            "languages": SUPPORTED_LANGUAGES,
        }, ensure_ascii=False)
        data = payload.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def serve_file(self, file_path, lang="en", translate=True):
        if not os.path.exists(file_path) or not os.path.isfile(file_path):
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"<h1>File {file_path} not found</h1>".encode("utf-8"))
            return

        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type or file_path.endswith(".html"):
            mime_type = "text/html"

        self.send_response(200)
        self.send_header("Content-Type", f"{mime_type}; charset=utf-8")
        self.end_headers()

        if translate and mime_type == "text/html" and lang != "en":
            key = f"{file_path}|{lang}"
            if key in translations_cache:
                content = translations_cache[key]
            else:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                meta_pattern = r'(<meta\s+name="description"\s+content=")([^"]+)(")'
                meta_match = re.search(meta_pattern, content)

                if meta_match:
                    original_desc = meta_match.group(2)
                    print(f"Found meta description: {original_desc}")
                    try:
                        translated_desc = translator.translate(original_desc, dest=lang).text
                        print(f"Translated meta description to: {translated_desc}")
                        content = re.sub(
                            meta_pattern,
                            lambda m: m.group(1) + translated_desc + m.group(3),
                            content
                        )
                    except Exception as e:
                        print(f"Error translating meta description: {e}")
                else:
                    print("No meta description tag found.")

                soup = BeautifulSoup(content, "html.parser")
                texts_to_translate = []
                text_elements = []

                for element in soup.descendants:
                    if not isinstance(element, NavigableString):
                        continue
                    if isinstance(element, Comment):
                        continue

                    parent = element.parent
                    if not parent:
                        continue
                    if parent.name in ["script", "style", "head", "title", "meta", "[document]"]:
                        continue

                    skip = False
                    for ancestor in element.parents:
                        if hasattr(ancestor, 'has_attr') and ancestor.has_attr("data-no-translate"):
                            skip = True
                            break
                    if skip:
                        continue

                    text = str(element).strip()
                    if text:
                        texts_to_translate.append(text)
                        text_elements.append(element)

                if texts_to_translate:
                    print(f"Translating {len(texts_to_translate)} body text items to {lang}")
                    translated_texts = self.translate_texts(texts_to_translate, lang)

                    for element, translated in zip(text_elements, translated_texts):
                        element.replace_with(translated.strip())

                content = str(soup)
                translations_cache[key] = content
                save_cache()

            self.wfile.write(content.encode("utf-8"))

        else:
            with open(file_path, "rb") as f:
                self.wfile.write(f.read())

    def translate_texts(self, texts, lang, chunk_size=50):
        """Translate texts in chunks with timeout handling"""
        translated = []

        for i in range(0, len(texts), chunk_size):
            chunk = texts[i:i + chunk_size]

            try:
                separator = " ||| "
                combined = separator.join(chunk)

                result = translator.translate(combined, dest=lang)
                translated_combined = result.text

                if separator in translated_combined:
                    chunk_translated = translated_combined.split(separator)
                else:
                    for alt_sep in [" | | | ", "|||", " | "]:
                        if alt_sep in translated_combined:
                            chunk_translated = translated_combined.split(alt_sep)
                            break
                    else:
                        chunk_translated = []
                        for text in chunk:
                            try:
                                chunk_translated.append(translator.translate(text, dest=lang).text)
                            except:
                                chunk_translated.append(text)

                translated.extend(chunk_translated)

            except Exception as e:
                print(f"Translation error for chunk {i//chunk_size + 1}: {e}")
                for text in chunk:
                    try:
                        translated.append(translator.translate(text, dest=lang).text)
                    except:
                        translated.append(text)

        return translated


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def run():
    port = 8080
    ip = get_local_ip()

    server = HTTPServer(("0.0.0.0", port), PageHandler)
    print(f"Server running at http://{ip}:{port}")
    print(f"Index page: http://{ip}:{port}/")
    print(f"Admin page: http://{ip}:{port}/admin")
    print(f"Sitemap:    http://{ip}:{port}/sitemap")
    print(f"All pages:  http://{ip}:{port}/all")
    print(f"API:        http://{ip}:{port}/api/sitemap")
    print(f"Translation cache loaded with {len(translations_cache)} entries")
    server.serve_forever()


if __name__ == "__main__":
    run()