from flask import Flask, render_template_string, request
import requests
import os

app = Flask(__name__)

# --- KONFIGURACE ---
FIO_TOKEN = "PsV2cZc1n8Sa9Fon7qe9emsK3zKEYwVT56Ca4Tu2DZ2gfj26oZuWuzW6FspNRYz2"
PRISTUPOVE_HESLO = "mojeheslo123" 
API_URL = f"https://www.fio.cz{FIO_TOKEN}/transactions.json"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Platby</title>
    <style>
        body { font-family: sans-serif; padding: 20px; background: #f4f4f4; }
        .platba { background: white; padding: 15px; margin-bottom: 10px; border-radius: 8px; border-left: 5px solid blue; }
    </style>
</head>
<body>
    <form method="GET">
        <input type="password" name="h" placeholder="Heslo">
        <button type="submit">Zobrazit/Aktualizovat</button>
    </form>
    <hr>
    {% if error %}<p style="color:red">{{ error }}</p>{% endif %}
    {% for p in platby %}
    <div class="platba">
        <strong>{{ p.castka }} {{ p.mena }}</strong><br>
        {{ p.datum }} | VS: {{ p.vs }} | {{ p.zprava }}
    </div>
    {% endfor %}
</body>
</html>
"""

@app.route('/')
def index():
    heslo = request.args.get('h')
    if heslo != PRISTUPOVE_HESLO:
        return render_template_string(HTML_TEMPLATE, error="Zadejte heslo")

    try:
        r = requests.get(API_URL, timeout=10)
        data = r.json()['accountStatement']['transactionList']['transaction']
        seznam = [{
            'castka': t.get('column1', {}).get('value'),
            'mena': t.get('column14', {}).get('value'),
            'datum': t.get('column0', {}).get('value')[:10],
            'zprava': t.get('column16', {}).get('value', '-'),
            'vs': t.get('column5', {}).get('value', '-')
        } for t in data[-20:]]
        return render_template_string(HTML_TEMPLATE, platby=reversed(seznam))
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, error=f"Chyba: {e}")

if __name__ == "__main__":
    app.run()
