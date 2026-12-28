# Conselho de IAs

Quatro agentes Gemini debatem um tema: Analista, Criativo, Cético e Juiz.
As chaves do Google AI Studio revezam automaticamente (se uma bater o limite
da conta grátis, a próxima assume).

## Configurar as chaves (nunca no código, nunca no chat)
No Render: serviço conselho-de-ias → Environment → Add Environment Variable
- Key: GEMINI_API_KEYS
- Value: chave1,chave2,chave3   (separadas por vírgula, sem espaços)

Local: GEMINI_API_KEYS=chave1,chave2,chave3 python3 app.py
