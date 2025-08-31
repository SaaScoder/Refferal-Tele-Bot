# Telegram Referral Bot

Een Telegram bot die toegang geeft tot een private groep **na 2 invites**.  
Gebouwd met [aiogram](https://docs.aiogram.dev/) en draait via **webhook mode** op Render.

## 🚀 Installatie

### Lokale test
```bash
pip install -r requirements.txt
export API_TOKEN="jouw_bot_token"
export DATABASE_URL="postgres://..."
export WEBHOOK_HOST="http://localhost:5000"
python bot.py
```

### Render Deploy
1. Push repo naar GitHub
2. Koppel repo aan Render (Web Service)
3. Zet de volgende **Environment Variables**:
   - `API_TOKEN` = BotFather token
   - `DATABASE_URL` = Postgres string (van Render DB)
   - `WEBHOOK_HOST` = `https://<jouw-service>.onrender.com`

Bot draait nu online 🎉
