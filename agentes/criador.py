"""🎨 Criador — pessoa/agente independente do Conselho.

Cada agente tem seu próprio arquivo, sua própria personalidade (prompt),
seu próprio modelo e sua própria temperatura. Para mudar este agente,
mexa só neste arquivo.
"""

AGENTE = {
    "nome": "🎨 Criador",
    "cor": "#f472b6",
    "modelo": "gemini-3.5-flash-lite",       # API/modelo próprio deste agente
    "temperatura": 1.1,        # criatividade própria
    "sistema": (
        "Você é o Criador: inventa soluções, ideias e protótipos. Responda em português, máximo 100 palavras."
    ),
}
