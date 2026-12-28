import os, json, itertools, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

# Chaves do Google AI Studio (Gemini) — NUNCA no código, só variável de ambiente.
# No Render: Environment -> GEMINI_API_KEYS = chave1,chave2,chave3
CHAVES = [c.strip() for c in os.environ.get("GEMINI_API_KEYS", "").split(",") if c.strip()]
MODELO = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
_revezamento = itertools.cycle(CHAVES) if CHAVES else None

AGENTES = [
    {"nome": "👑 Gerente", "cor": "#f59e0b",
     "sistema": "Você é o Gerente da equipe de IAs: organiza o debate, distribui o foco de cada um e mantém todos no tema. Responda em português, máximo 90 palavras."},
    {"nome": "🧠 Analista", "cor": "#38bdf8",
     "sistema": "Você é o Analista: lógico, usa dados e estrutura. Responda em português, máximo 100 palavras."},
    {"nome": "🎨 Criador", "cor": "#f472b6",
     "sistema": "Você é o Criador: inventa soluções, ideias e protótipos. Responda em português, máximo 100 palavras."},
    {"nome": "💻 Programador", "cor": "#22d3ee",
     "sistema": "Você é o Programador: escreve e explica código quando o tema pede, foca em implementação. Responda em português, máximo 130 palavras."},
    {"nome": "🔍 Revisor de Código", "cor": "#a78bfa",
     "sistema": "Você é o Revisor de Código: encontra bugs, falhas de segurança e melhorias no que os outros propõem. Responda em português, máximo 100 palavras."},
    {"nome": "🧪 Testador", "cor": "#4ade80",
     "sistema": "Você é o Testador: pensa em casos extremos, testes e o que pode quebrar. Responda em português, máximo 100 palavras."},
    {"nome": "🧐 Cético", "cor": "#fbbf24",
     "sistema": "Você é o Cético: questiona premissas, aponta riscos e falhas dos outros. Responda em português, máximo 100 palavras."},
    {"nome": "💰 Economista", "cor": "#34d399",
     "sistema": "Você é o Economista: pensa em dinheiro, custo, retorno e mercado. Responda em português, máximo 100 palavras."},
    {"nome": "🚀 Empreendedor", "cor": "#fb923c",
     "sistema": "Você é o Empreendedor: oportunidade, execução rápida e crescimento. Responda em português, máximo 100 palavras."},
    {"nome": "⚖️ Juiz", "cor": "#e5e7eb",
     "sistema": "Você é o Juiz: resume o debate da equipe, decide o melhor caminho e justifica. Responda em português, máximo 150 palavras."},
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
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,sans-serif;background:#212121;color:#ececec;height:100dvh;display:flex}
aside{width:250px;background:#171717;padding:18px 14px;overflow-y:auto;flex-shrink:0}
aside h2{font-size:16px;margin:0 0 4px}aside .sub{font-size:12px;opacity:.55;margin-bottom:16px}
.agente{display:flex;gap:10px;align-items:center;padding:9px 10px;border-radius:10px}
.agente:hover{background:#2a2a2a}.avatar{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:17px;background:#2f2f2f;border:2px solid var(--c);flex-shrink:0}
.agente b{font-size:14px;display:block}.agente span{font-size:11.5px;opacity:.55}
main{flex:1;display:flex;flex-direction:column;min-width:0}
#chat{flex:1;overflow-y:auto;padding:26px 18px}
.wrap{max-width:760px;margin:0 auto}
.msg{display:flex;gap:12px;margin:22px 0;line-height:1.65}
.msg .avatar{margin-top:2px}.msg .nome{font-weight:700;font-size:14px;margin-bottom:3px}
.msg .nome small{opacity:.45;font-weight:400;margin-left:6px}
.msg p{margin:0;white-space:pre-wrap}
.usuario{flex-direction:row-reverse}.usuario .bolha{background:#2f2f2f;border-radius:20px;padding:11px 16px;max-width:75%}
.bemvindo{text-align:center;margin-top:12vh}.bemvindo h1{font-size:30px;font-weight:600}
.bemvindo p{opacity:.6}
.sugestoes{display:flex;flex-wrap:wrap;gap:9px;justify-content:center;margin-top:22px}
.chip{border:1px solid #3a3a3a;border-radius:999px;padding:9px 15px;font-size:13.5px;cursor:pointer;color:#d4d4d4}
.chip:hover{background:#2a2a2a}
footer{padding:12px 18px 20px}
form{max-width:760px;margin:0 auto;display:flex;gap:10px;background:#2f2f2f;border-radius:26px;padding:8px 8px 8px 20px;align-items:center}
input{flex:1;background:none;border:0;outline:none;color:#fff;font-size:16px}
select{background:#212121;color:#ececec;border:1px solid #3a3a3a;border-radius:999px;padding:8px}
button{width:40px;height:40px;border:0;border-radius:50%;background:#ececec;color:#111;font-size:18px;cursor:pointer;flex-shrink:0}
button:disabled{opacity:.4}
.aviso{text-align:center;font-size:12px;opacity:.45;margin-top:9px}
.digitando{opacity:.6;font-style:italic}
@media(max-width:720px){aside{display:none}}
</style></head><body>
<aside><h2>🤖 Conselho de IAs</h2><div class="sub">10 agentes · Gemini</div><div id="lista"></div></aside>
<main><div id="chat"><div class="wrap" id="wrap">
<div class="bemvindo" id="bemvindo"><h1>Como posso ajudar?</h1>
<p>Envie um tema e os 10 agentes debatem: o Gerente organiza, cada especialista opina e o Juiz decide.</p>
<div class="sugestoes">
<span class="chip">Vale a pena largar o CLT para home office?</span>
<span class="chip">Crie um app de lista de tarefas em Python</span>
<span class="chip">IA vai substituir programadores?</span>
<span class="chip">Como ganhar R$ 2.000 extras esse mês?</span>
</div></div></div></div>
<footer><form id="f">
<input id="tema" placeholder="Mensagem para o conselho…" autocomplete="off" required>
<select id="rodadas" title="Rodadas"><option value="1">1 rodada</option><option value="2" selected>2 rodadas</option><option value="3">3 rodadas</option></select>
<button id="btn" title="Enviar">↑</button></form>
<div class="aviso">Os agentes podem errar. Confira informações importantes.</div></footer>
</main>
<script>
const AGENTES=[["👑","Gerente","organiza a equipe","#f59e0b"],["🧠","Analista","dados e lógica","#38bdf8"],
["🎨","Criador","ideias e soluções","#f472b6"],["💻","Programador","escreve código","#22d3ee"],
["🔍","Revisor de Código","bugs e segurança","#a78bfa"],["🧪","Testador","casos extremos","#4ade80"],
["🧐","Cético","riscos e falhas","#fbbf24"],["💰","Economista","custo e retorno","#34d399"],
["🚀","Empreendedor","oportunidade","#fb923c"],["⚖️","Juiz","veredito final","#e5e7eb"]];
document.getElementById('lista').innerHTML=AGENTES.map(a=>
`<div class="agente"><div class="avatar" style="--c:${a[3]}">${a[0]}</div><div><b>${a[1]}</b><span>${a[2]}</span></div></div>`).join('');
const wrap=document.getElementById('wrap'),chat=document.getElementById('chat'),temaEl=document.getElementById('tema');
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{temaEl.value=c.textContent;document.getElementById('f').requestSubmit()});
function bolhaUsuario(texto){const d=document.createElement('div');d.className='msg usuario';
d.innerHTML='<div class="bolha"></div>';d.querySelector('.bolha').textContent=texto;wrap.appendChild(d)}
function bolhaAgente(m,ultimo){const a=AGENTES.find(x=>m.nome.includes(x[1]))||AGENTES[0];
const d=document.createElement('div');d.className='msg';
d.innerHTML=`<div class="avatar" style="--c:${m.cor}">${a[0]}</div><div><div class="nome"></div><p></p></div>`;
d.querySelector('.nome').innerHTML='';
const nome=document.createElement('span');nome.textContent=m.nome.replace(/^\S+\s/,'');
const small=document.createElement('small');small.textContent=ultimo?'veredito final':'rodada '+m.rodada;
d.querySelector('.nome').append(nome,small);
d.querySelector('p').textContent=m.texto;wrap.appendChild(d)}
document.getElementById('f').onsubmit=async e=>{e.preventDefault();
const tema=temaEl.value.trim();if(!tema)return;temaEl.value='';
const bv=document.getElementById('bemvindo');if(bv)bv.remove();
bolhaUsuario(tema);chat.scrollTop=chat.scrollHeight;
const btn=document.getElementById('btn');btn.disabled=true;
const dig=document.createElement('div');dig.className='msg digitando';
dig.innerHTML='<div class="avatar" style="--c:#f59e0b">👑</div><p>A equipe está debatendo…</p>';
wrap.appendChild(dig);chat.scrollTop=chat.scrollHeight;
try{const r=await fetch('/debater',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({tema,rodadas:+document.getElementById('rodadas').value})});
const d=await r.json();dig.remove();
if(d.erro==='sem_chave'){bolhaAgente({nome:'👑 Gerente',cor:'#f59e0b',rodada:0,texto:'Falta configurar as chaves no Render (variável GEMINI_API_KEYS). Assim que colar, a equipe entra em ação.'},false);return}
if(d.erro){bolhaAgente({nome:'👑 Gerente',cor:'#f59e0b',rodada:0,texto:'Erro ao chamar o Gemini: '+d.erro},false);return}
d.transcricao.forEach((m,i)=>setTimeout(()=>{bolhaAgente(m,i===d.transcricao.length-1);chat.scrollTop=chat.scrollHeight},i*450));
}catch(err){dig.remove();bolhaAgente({nome:'👑 Gerente',cor:'#f59e0b',rodada:0,texto:'Erro: '+err},false)}
finally{btn.disabled=false;temaEl.focus()}};
</script></body></html>
"""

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
        resultado = debater(str(dados.get("tema", ""))[:500], rodadas=max(1,min(3,int(dados.get("rodadas",2)))))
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
