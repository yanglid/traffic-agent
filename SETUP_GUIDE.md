# Setup Guide: Get Your API Keys

## Why Do You Need These?

**🗺️ Google Maps API Key**: Gets real-time traffic data and directions  
**📧 Gmail App Password**: Sends you traffic alerts and reads your calendar  
**🤖 OpenAI API Key**: Powers the AI agent and evaluation system

## Quick Setup (5 minutes)

### 1. Google Maps API Key

1. **Go to**: [Google Cloud Console](https://console.cloud.google.com/)
2. **Create Project**: Click "New Project" → Name it "Traffic Agent" → Create
3. **Enable APIs**: Go to "APIs & Services" → "Library" → Enable these:
   - Maps JavaScript API
   - Directions API  
   - Distance Matrix API
4. **Get Key**: Go to "Credentials" → "Create Credentials" → "API Key" → Copy it
5. **Add Billing**: Go to "Billing" → Add payment method (Google gives $200/month free)

### 2. Gmail App Password

1. **Enable 2FA**: Go to [Google Security](https://myaccount.google.com/security) → "2-Step Verification" → Set it up
2. **Get App Password**: Same page → "App passwords" → Select "Mail" → "Other" → Name it "Traffic Agent" → Generate
3. **Copy Password**: Save the 16-character code (looks like: `abcd efgh ijkl mnop`)

### 3. OpenAI API Key

1. **Go to**: [OpenAI Platform](https://platform.openai.com/)
2. **Sign up/Login**: Create account or sign in
3. **Get Key**: Go to "API Keys" → "Create new secret key" → Copy it (starts with `sk-`)
4. **Add Billing**: Add payment method (usually costs $1-5/month for personal use)

### 4. Configure Your App

1. **Copy template**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file** with your keys:
   ```bash
   GOOGLE_MAPS_API_KEY=your_google_maps_key_here
   GMAIL_USER=your.email@gmail.com
   GMAIL_APP_PASSWORD=your_16_character_password
   OPENAI_API_KEY=sk-your_openai_key_here
   ```

3. **Test it works**:
   ```bash
   python -c "from src.traffic_agent.main import TrafficAgent; print('✅ Setup complete!')"
   ```

## That's It! 🎉

Your Traffic Agent is ready to:
- ✅ Check real-time traffic conditions
- ✅ Send you email alerts about delays  
- ✅ Read your calendar for meeting times
- ✅ Suggest optimal departure times

## Troubleshooting

**Google Maps "Invalid Key"**: Make sure billing is enabled  
**Gmail "Authentication Failed"**: Check that 2FA is on and app password is correct  
**OpenAI "Invalid Key"**: Make sure you copied the full key starting with `sk-`

**Still stuck?** Check the error message - it usually tells you exactly what's wrong!