from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io

app = Flask(__name__)

# -----------------------------------------------------
# Funções auxiliares
# -----------------------------------------------------
def extract_pdf_text(file_bytes):
    """Extrai o texto de um PDF recebido como bytes."""
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text[:8000]


def fetch_url_content(url):
    """Baixa e resume conteúdo HTML de uma URL."""
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        text = " ".join(p.get_text() for p in soup.find_all("p"))
        return text[:4000] or "[⚠️ Nenhum texto encontrado nas tags <p>]"
    except Exception as e:
        return f"[Erro ao acessar {url}] {str(e)}"


# -----------------------------------------------------
# Rotas principais
# -----------------------------------------------------
@app.route("/")
def home():
    return "✅ Servidor Flask completo rodando no F: — pronto para integração com Poe!"


@app.route("/poe", methods=["POST"])
def poe_endpoint():
    """Endpoint que recebe mensagens do Poe."""
    data = request.get_json(force=True)
    message = data.get("message", "")
    print(f"📩 /poe recebeu: {message}")

    if "http" in message:
        parts = message.split("http", 1)
        url = "http" + parts[1].split()[0]
        content = fetch_url_content(url)
        reply = f"🛰️ Conteúdo resumido de {url}:\n\n{content}"
    else:
        reply = f"Comando recebido: {message}"

    return jsonify({"reply": reply})


@app.route("/upload", methods=["POST"])
def upload_pdf():
    """Endpoint para upload de PDF e extração de texto."""
    uploaded = request.files.get("file")
    if not uploaded:
        return jsonify({"reply": "Nenhum arquivo recebido."}), 400

    pdf_bytes = uploaded.read()
    text = extract_pdf_text(pdf_bytes)
    reply = f"📄 PDF processado!\n\n{text[:1000]}"
    print(f"📂 /upload processou {uploaded.filename}")

    return jsonify({"reply": reply})


# -----------------------------------------------------
# Inicialização
# -----------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)