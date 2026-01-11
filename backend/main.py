from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import ccxt
from openai import OpenAI
import asyncio
import time

app = FastAPI()

# --- Configuration du Middleware CORS ---
origins = [
    "http://localhost:5173",  # L'origine du frontend Vite
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Autorise toutes les méthodes
    allow_headers=["*"],  # Autorise tous les en-têtes
)

# --- Configuration (IMPORTANT: Ne mettez pas vos vraies clés ici) ---
# Utilisez des variables d'environnement dans une application réelle
EXCHANGE_API_KEY = 'VOTRE_CLE_API_BINANCE'
EXCHANGE_API_SECRET = 'VOTRE_CLE_SECRETE_BINANCE'
DEEPSEEK_API_KEY = 'VOTRE_CLE_API_DEEPSEEK'

# Initialisation des clients
# Assurez-vous que l'échange est correctement configuré pour le paper trading si disponible
exchange = ccxt.binance({
    'apiKey': EXCHANGE_API_KEY,
    'secret': EXCHANGE_API_SECRET,
    # 'options': {
    #     'defaultType': 'spot',
    #     'test': True,  # Activer le mode testnet/sandbox pour Binance
    # }
})

deepseek_client = OpenAI(
    base_url="https://api.deepseek.com",
    api_key=DEEPSEEK_API_KEY
)

# Variable pour contrôler l'état du bot
bot_running = False

# --- Fonctions du Bot ---

def get_market_data(symbol='BTC/USDT'):
    """Récupère les données du marché pour un symbole donné."""
    try:
        ticker = exchange.fetch_ticker(symbol)
        print(f"Prix actuel de {symbol}: {ticker['last']}")
        return ticker['last']
    except Exception as e:
        print(f"Erreur lors de la récupération des données du marché: {e}")
        return None

async def get_ai_decision(price_data):
    """Prend une décision de trading en utilisant l'API DeepSeek."""
    prompt = f"Le prix actuel du BTC/USDT est de ${price_data}. En analysant les tendances actuelles du marché (sans données en temps réel), devrais-je 'acheter', 'vendre' ou 'attendre' ? Répondez par un seul mot."
    try:
        response = deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "Vous êtes un assistant de trading de cryptomonnaies."},
                {"role": "user", "content": prompt}
            ]
        )
        decision = response.choices[0].message.content.lower()
        print(f"Décision de l'IA: {decision}")
        return decision
    except Exception as e:
        print(f"Erreur lors de la prise de décision de l'IA: {e}")
        return "attendre"

async def trading_bot_loop():
    """La boucle principale du bot de trading."""
    global bot_running
    print("Le bot de trading démarre...")
    bot_running = True
    while bot_running:
        price = get_market_data()
        if price:
            decision = await get_ai_decision(price)
            if "acheter" in decision:
                print("ACTION: Simulation d'un ordre d'ACHAT.")
                # exchange.create_market_buy_order('BTC/USDT', 0.001) # Exemple réel
            elif "vendre" in decision:
                print("ACTION: Simulation d'un ordre de VENTE.")
                # exchange.create_market_sell_order('BTC/USDT', 0.001) # Exemple réel
            else:
                print("ACTION: Attente.")

        # Attendre 60 secondes avant la prochaine itération
        await asyncio.sleep(60)
    print("Le bot de trading est arrêté.")

# --- Points de terminaison de l'API ---

@app.get("/start-bot")
async def start_bot():
    """Démarre le bot de trading en arrière-plan."""
    global bot_running
    if not bot_running:
        # Démarre la boucle du bot dans une tâche de fond
        asyncio.create_task(trading_bot_loop())
        return {"status": "Le bot de trading a démarré."}
    return {"status": "Le bot est déjà en cours d'exécution."}

@app.get("/stop-bot")
async def stop_bot():
    """Arrête le bot de trading."""
    global bot_running
    if bot_running:
        bot_running = False
        return {"status": "Le bot de trading s'arrête."}
    return {"status": "Le bot n'est pas en cours d'exécution."}

@app.get("/status")
def get_status():
    """Renvoie le statut actuel du bot."""
    return {"bot_running": bot_running}

# --- Démarrage de l'application (pour le développement) ---

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
