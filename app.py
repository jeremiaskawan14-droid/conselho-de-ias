import os, json, itertools, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

# Chaves do Google AI Studio (Gemini) — NUNCA no código, só variável de ambiente.
# No Render: Environment -> GEMINI_API_KEYS = chave1,chave2,chave3
CHAVES = [c.strip() for c in os.environ.get("GEMINI_API_KEYS", "").split(",") if c.strip()]
MODELO = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
_revezamento = itertools.cycle(CHAVES) if CHAVES else None

AGENTES = [
    {"nome": "🧠 Analista", "cor": "#38bdf8",
     "sistema": "Você é o Analista: lógico, usa dados e estrutura. Responda em português, máximo 120 palavras."},
    {"nome": "🎨 Criativo", "cor": "#f472b6",
     "sistema": "Você é o Criativo: ideias fora da caixa, analogias e possibilidades. Responda em português, máximo 120 palavras."},
    {"nome": "🧐 Cético", "cor": "#fbbf24",
     "sistema": "Você é o Cético: questiona premissas, aponta riscos e falhas dos outros. Responda em português, máximo 120 palavras."},
    {"nome": "⚖️ Juiz", "cor": "#34d399",
     "sistema": "Você é o Juiz: resume o debate, decide o melhor caminho e justifica. Responda em português, máximo 150 palavras."},
]

def chamar_gemini(sistema, prompt):
    """Chama o Gemini revezando as chaves; se uma falhar/limitar, tenta a próxima."""
    if not CHAVES:
        return None, "sem_chave"
    ultimo_erro = None
    for _ in range(len(CHAVES)):
        chave = next(_revezamento)
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
               f"{MODELO}:generateContent?key={chave}")
        corpo = json.dumps({
            "system_instruction": {"parts": [{"text": sistema}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.9, "maxOutputTokens": 400},
        }).encode()
        req = urllib.request.Request(url, data=corpo,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                dados = json.loads(r.read())
            texto = dados["candidates"][0]["content"]["parts"][0]["text"]
            return texto.strip(), None
        except urllib.error.HTTPError as e:
            ultimo_erro = f"HTTP {e.code}"
            if e.code in (400, 403):  # chave inválida: tenta a próxima mesmo assim
                continue
            continue  # 429 (limite) etc: revezar é justamente pra isso
        except Exception as e:
            ultimo_erro = str(e)
    return None, ultimo_erro

def debater(tema, rodadas=2):
    historico = []
    transcricao = []
    for rodada in range(rodadas):
        for agente in AGENTES[:-1]:  # Juiz só no final
            contexto = "\n".join(f"{h['nome']}: {h['texto']}" for h in historico[-6:])
            prompt = (f"Tema do debate: {tema}\n\n"
                      + (f"O que já foi dito:\n{contexto}\n\n" if contexto else "")
                      + "Dê sua posição e responda aos outros se discordar.")
            texto, erro = chamar_gemini(agente["sistema"], prompt)
            if texto is None:
                return {"erro": erro, "transcricao": transcricao}
            item = {"nome": agente["nome"], "cor": agente["cor"],
                    "rodada": rodada + 1, "texto": texto}
            historico.append(item)
            transcricao.append(item)
    contexto = "\n".join(f"{h['nome']}: {h['texto']}" for h in historico)
    texto, erro = chamar_gemini(
        AGENTES[-1]["sistema"],
        f"Tema: {tema}\n\nDebate completo:\n{contexto}\n\nDê o veredito final.")
    if texto is None:
        return {"erro": erro, "transcricao": transcricao}
    transcricao.append({"nome": AGENTES[-1]["nome"], "cor": AGENTES[-1]["cor"],
                        "rodada": rodadas + 1, "texto": texto})
    return {"transcricao": transcricao}

PAGINA = """<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Conselho de IAs</title><style>
body{margin:0;font-family:system-ui,sans-serif;background:#070b16;color:#e5e7eb}
main{max-width:820px;margin:0 auto;padding:28px 18px 60px}
h1{font-size:34px;margin:0 0 6px} .sub{opacity:.75;margin-bottom:22px}
form{display:flex;gap:10px}input{flex:1;padding:15px;border-radius:12px;border:1px solid #26324d;background:#0d1526;color:#fff;font-size:16px}
button{padding:15px 22px;border:0;border-radius:12px;background:#7c3aed;color:#fff;font-weight:800;cursor:pointer}
.card{background:#0d1526;border:1px solid #26324d;border-left:6px solid #888;border-radius:14px;padding:16px;margin:14px 0}
.nome{font-weight:800;margin-bottom:6px}.rodada{opacity:.55;font-size:12px}
#status{margin:16px 0;opacity:.85}
</style></head><body><main>
<h1>🤖 Conselho de IAs</h1>
<div class="sub">Quatro inteligências debatem o seu tema: Analista, Criativo, Cético e o Juiz decide. Powered by Gemini.</div>
<form id="f"><input id="tema" placeholder="Ex.: Vale a pena largar o CLT para trabalhar home office?" required>
<button>Debater</button></form>
<div id="status"></div><div id="out"></div>
<script>
document.getElementById('f').onsubmit=async e=>{e.preventDefault();
const tema=document.getElementById('tema').value,out=document.getElementById('out'),
st=document.getElementById('status');out.innerHTML='';
st.textContent='As IAs estão debatendo… (pode levar ~30s)';
try{const r=await fetch('/debater',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({tema})});const d=await r.json();
if(d.erro==='sem_chave'){st.textContent='⚠️ Falta configurar as chaves: no Render, Environment → GEMINI_API_KEYS = chave1,chave2,chave3';return}
if(d.erro){st.textContent='Erro ao chamar o Gemini: '+d.erro;return}
st.textContent='Debate concluído:';
d.transcricao.forEach(m=>{const div=document.createElement('div');div.className='card';
div.style.borderLeftColor=m.cor;
div.innerHTML='<div class="nome"></div><div class="rodada"></div><p></p>';
div.querySelector('.nome').textContent=m.nome;
div.querySelector('.rodada').textContent='Rodada '+m.rodada;
div.querySelector('p').textContent=m.texto;out.appendChild(div)});
}catch(err){st.textContent='Erro: '+err}};
</script></main></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/saude":
            corpo = json.dumps({"status": "ok", "chaves_configuradas": len(CHAVES)}).encode()
            tipo = "application/json"
        else:
            corpo = PAGINA.encode()
            tipo = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_POST(self):
        if self.path != "/debater":
            self.send_response(404); self.end_headers(); return
        tamanho = int(self.headers.get("Content-Length", 0))
        dados = json.loads(self.rfile.read(tamanho) or b"{}")
        resultado = debater(str(dados.get("tema", ""))[:500])
        corpo = json.dumps(resultado, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", "10000"))
    print(f"Conselho de IAs na porta {porta} · {len(CHAVES)} chave(s) configurada(s)")
    HTTPServer(("0.0.0.0", porta), Handler).serve_forever()
