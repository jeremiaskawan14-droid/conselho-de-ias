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
    {"nome": "💰 Economista", "cor": "#4ade80",
     "sistema": "Você é o Economista: pensa em dinheiro, custo, retorno e mercado. Responda em português, máximo 100 palavras."},
    {"nome": "🔮 Visionário", "cor": "#c084fc",
     "sistema": "Você é o Visionário: pensa no futuro, tendências e no que isso vira em 5-10 anos. Responda em português, máximo 100 palavras."},
    {"nome": "🛠️ Engenheiro", "cor": "#fb923c",
     "sistema": "Você é o Engenheiro: prático, foca em como construir, passos e viabilidade técnica. Responda em português, máximo 100 palavras."},
    {"nome": "❤️ Humanista", "cor": "#f87171",
     "sistema": "Você é o Humanista: pensa nas pessoas, ética, bem-estar e impacto humano. Responda em português, máximo 100 palavras."},
    {"nome": "📚 Historiador", "cor": "#d4a373",
     "sistema": "Você é o Historiador: traz exemplos do passado e lições de casos parecidos. Responda em português, máximo 100 palavras."},
    {"nome": "🚀 Empreendedor", "cor": "#22d3ee",
     "sistema": "Você é o Empreendedor: pensa em oportunidade, execução rápida e crescimento. Responda em português, máximo 100 palavras."},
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
<title>Conselho de IAs — Debate de Inteligências</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,sans-serif;background:#05070f;color:#e5e7eb;overflow-x:hidden}
.orb{position:fixed;border-radius:50%;filter:blur(90px);opacity:.5;z-index:0;animation:flutuar 14s ease-in-out infinite alternate}
.o1{width:480px;height:480px;background:#7c3aed;top:-160px;left:-120px}
.o2{width:420px;height:420px;background:#0891b2;bottom:-140px;right:-100px;animation-delay:-6s}
.o3{width:280px;height:280px;background:#db2777;top:45%;left:55%;opacity:.28;animation-delay:-3s}
@keyframes flutuar{from{transform:translateY(0) scale(1)}to{transform:translateY(60px) scale(1.12)}}
main{position:relative;z-index:1;max-width:880px;margin:0 auto;padding:44px 18px 70px}
.badge{display:inline-block;padding:6px 14px;border:1px solid #334155;border-radius:999px;font-size:13px;color:#a5b4fc;background:rgba(99,102,241,.12)}
h1{font-size:clamp(38px,7vw,58px);margin:16px 0 8px;line-height:1.05}
h1 .grad{background:linear-gradient(90deg,#38bdf8,#a78bfa,#f472b6);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{opacity:.78;font-size:17px;max-width:640px;line-height:1.55}
.agentes{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:28px 0}
.agente{background:rgba(13,21,38,.82);border:1px solid #26324d;border-radius:16px;padding:16px;transition:.25s}
.agente:hover{transform:translateY(-4px);border-color:var(--c)}
.agente .icone{font-size:30px}.agente h3{margin:8px 0 4px;color:var(--c)}
.agente p{margin:0;font-size:13.5px;opacity:.75;line-height:1.45}
form{display:flex;gap:10px;margin-top:6px}
input{flex:1;padding:16px;border-radius:14px;border:1px solid #334155;background:rgba(13,21,38,.9);color:#fff;font-size:16px;outline:none}
input:focus{border-color:#8b5cf6;box-shadow:0 0 0 3px rgba(139,92,246,.25)}
button{padding:16px 26px;border:0;border-radius:14px;background:linear-gradient(135deg,#7c3aed,#db2777);color:#fff;font-weight:800;font-size:16px;cursor:pointer;transition:.2s}
button:hover{transform:translateY(-2px);box-shadow:0 10px 28px rgba(124,58,237,.45)}
button:disabled{opacity:.55;transform:none}
.exemplos{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.chip{padding:8px 13px;border:1px solid #334155;border-radius:999px;background:rgba(15,23,42,.8);font-size:13px;cursor:pointer;color:#cbd5e1}
.chip:hover{border-color:#8b5cf6;color:#fff}
#status{margin:20px 0;opacity:.9;min-height:22px}
.pontos span{display:inline-block;width:8px;height:8px;margin-right:5px;border-radius:50%;background:#a78bfa;animation:pulso 1s infinite}
.pontos span:nth-child(2){animation-delay:.18s}.pontos span:nth-child(3){animation-delay:.36s}
@keyframes pulso{0%,100%{transform:translateY(0);opacity:.4}50%{transform:translateY(-6px);opacity:1}}
.card{background:rgba(13,21,38,.9);border:1px solid #26324d;border-left:6px solid #888;border-radius:16px;padding:18px;margin:14px 0;animation:entrar .5s both}
@keyframes entrar{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.nome{font-weight:800;font-size:17px}.rodada{opacity:.5;font-size:12px;margin-top:2px}
.card p{line-height:1.6;margin:10px 0 0}
.veredito{border-width:1px;border-style:solid;box-shadow:0 0 34px rgba(52,211,153,.18)}

.como{margin-top:52px}.como h2{font-size:26px}
.passos{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.passo{background:rgba(13,21,38,.82);border:1px solid #26324d;border-radius:16px;padding:18px}
.passo b{display:inline-flex;width:34px;height:34px;align-items:center;justify-content:center;border-radius:50%;background:linear-gradient(135deg,#7c3aed,#db2777);font-size:16px}
.passo h4{margin:12px 0 5px}.passo p{margin:0;opacity:.72;font-size:14px;line-height:1.5}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:14px;text-align:center}
.stats div{background:rgba(13,21,38,.82);border:1px solid #26324d;border-radius:16px;padding:16px}
.stats strong{display:block;font-size:28px;background:linear-gradient(90deg,#38bdf8,#f472b6);-webkit-background-clip:text;background-clip:text;color:transparent}
.stats span{opacity:.65;font-size:13px}
.barra{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:26px}
.barra select{padding:10px;border-radius:10px;background:#0d1526;color:#fff;border:1px solid #334155}
#copiar{padding:11px 18px;font-size:14px;background:#1e293b}
#historico{margin-top:18px}.hist{padding:12px 16px;border:1px solid #26324d;border-radius:12px;margin:8px 0;background:rgba(13,21,38,.7);cursor:pointer;font-size:14px}
.hist:hover{border-color:#8b5cf6}
footer{margin-top:44px;text-align:center;opacity:.5;font-size:13px;line-height:1.7}
</style></head><body>
<div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
<main>
<span class="badge">✦ Sistema multi-agente · Gemini</span>
<h1>Conselho<br><span class="grad">de IAs</span></h1>
<p class="sub">Dez inteligências artificiais debatem o seu tema em rodadas, respondendo e discordando uma da outra — até o Juiz dar o veredito final.</p>
<div class="agentes">
<div class="agente" style="--c:#38bdf8"><div class="icone">🧠</div><h3>Analista</h3><p>Lógica, dados e estrutura. Quebra o problema em partes.</p></div>
<div class="agente" style="--c:#f472b6"><div class="icone">🎨</div><h3>Criativo</h3><p>Ideias fora da caixa, analogias e possibilidades novas.</p></div>
<div class="agente" style="--c:#fbbf24"><div class="icone">🧐</div><h3>Cético</h3><p>Questiona premissas e aponta riscos que ninguém viu.</p></div>
<div class="agente" style="--c:#4ade80"><div class="icone">💰</div><h3>Economista</h3><p>Dinheiro, custo, retorno e mercado.</p></div>
<div class="agente" style="--c:#c084fc"><div class="icone">🔮</div><h3>Visionário</h3><p>Futuro e tendências de 5 a 10 anos.</p></div>
<div class="agente" style="--c:#fb923c"><div class="icone">🛠️</div><h3>Engenheiro</h3><p>Como construir, passos e viabilidade.</p></div>
<div class="agente" style="--c:#f87171"><div class="icone">❤️</div><h3>Humanista</h3><p>Pessoas, ética e impacto humano.</p></div>
<div class="agente" style="--c:#d4a373"><div class="icone">📚</div><h3>Historiador</h3><p>Exemplos e lições do passado.</p></div>
<div class="agente" style="--c:#22d3ee"><div class="icone">🚀</div><h3>Empreendedor</h3><p>Oportunidade e execução rápida.</p></div>
<div class="agente" style="--c:#34d399"><div class="icone">⚖️</div><h3>Juiz</h3><p>Resume o debate e decide o melhor caminho, com justificativa.</p></div>
</div>
<form id="f"><input id="tema" placeholder="Qual tema as IAs vão debater?" required>
<button id="btn">Debater ⚔️</button></form>
<div class="exemplos">
<span class="chip">Vale a pena largar o CLT para home office?</span>
<span class="chip">IA vai substituir programadores?</span>
<span class="chip">Estudar Unity ou Godot em 2026?</span>
<span class="chip">Abrir uma assistência técnica própria?</span>
</div>
<div id="status"></div><div id="out"></div>

<section class="como">
<h2>Como funciona</h2>
<div class="passos">
<div class="passo"><b>1</b><h4>Você lança o tema</h4><p>Qualquer pergunta, decisão ou polêmica.</p></div>
<div class="passo"><b>2</b><h4>As IAs debatem</h4><p>Nove especialistas argumentam e se respondem em rodadas.</p></div>
<div class="passo"><b>3</b><h4>O Juiz decide</h4><p>Veredito final com o melhor caminho e a justificativa.</p></div>
</div>
<div class="stats">
<div><strong>10</strong><span>agentes</span></div>
<div><strong>3</strong><span>chaves revezando</span></div>
<div><strong>24/7</strong><span>no ar</span></div>
<div><strong>R$ 0</strong><span>custo (conta grátis)</span></div>
</div>
</section>
<div class="barra">
<label>Rodadas:
<select id="rodadas"><option value="1">1 (rápido)</option><option value="2" selected>2 (padrão)</option><option value="3">3 (profundo)</option></select></label>
<button id="copiar" type="button">📋 Copiar debate</button>
</div>
<div id="historico"></div>
<footer>Feito por Jeremias Constancio · Agentes movidos pelo Gemini (Google AI Studio)<br>As chaves revezam automaticamente para nunca travar no limite gratuito.</footer>
</main>
<script>
const temaEl=document.getElementById('tema');
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{temaEl.value=c.textContent;temaEl.focus()});

let ultimoDebate='';
document.getElementById('copiar').onclick=async()=>{
 if(!ultimoDebate){alert('Faça um debate primeiro 🙂');return}
 await navigator.clipboard.writeText(ultimoDebate);alert('Debate copiado!')};
function salvarHistorico(tema){
 const h=JSON.parse(localStorage.getItem('debates')||'[]');
 if(!h.includes(tema))h.unshift(tema);
 localStorage.setItem('debates',JSON.stringify(h.slice(0,6)));mostrarHistorico()}
function mostrarHistorico(){
 const h=JSON.parse(localStorage.getItem('debates')||'[]');
 const box=document.getElementById('historico');
 box.innerHTML=h.length?'<h3 style="opacity:.8">🕘 Temas recentes</h3>':'';
 h.forEach(t=>{const d=document.createElement('div');d.className='hist';d.textContent=t;
 d.onclick=()=>{temaEl.value=t;window.scrollTo({top:0,behavior:'smooth'})};box.appendChild(d)})}
mostrarHistorico();
document.getElementById('f').onsubmit=async e=>{e.preventDefault();
const out=document.getElementById('out'),st=document.getElementById('status'),btn=document.getElementById('btn');
out.innerHTML='';btn.disabled=true;
st.innerHTML='As IAs estão debatendo <span class="pontos"><span></span><span></span><span></span></span>';
try{const r=await fetch('/debater',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({tema:temaEl.value,rodadas:+document.getElementById('rodadas').value})});const d=await r.json();
if(d.erro==='sem_chave'){st.textContent='⚠️ Falta configurar as chaves no Render (GEMINI_API_KEYS).';return}
if(d.erro){st.textContent='Erro ao chamar o Gemini: '+d.erro;return}
st.textContent='🏁 Debate concluído — veredito no final:';salvarHistorico(temaEl.value);ultimoDebate='Tema: '+temaEl.value+'\n\n'+d.transcricao.map(m=>m.nome+': '+m.texto).join('\n\n');
d.transcricao.forEach((m,i)=>{const div=document.createElement('div');
div.className='card'+(i===d.transcricao.length-1?' veredito':'');
div.style.borderLeftColor=m.cor;if(i===d.transcricao.length-1)div.style.borderColor=m.cor;
div.style.animationDelay=(i*0.35)+'s';
div.innerHTML='<div class="nome"></div><div class="rodada"></div><p></p>';
div.querySelector('.nome').textContent=m.nome;
div.querySelector('.rodada').textContent=i===d.transcricao.length-1?'Veredito final':'Rodada '+m.rodada;
div.querySelector('p').textContent=m.texto;out.appendChild(div)});
}catch(err){st.textContent='Erro: '+err}finally{btn.disabled=false}};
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
