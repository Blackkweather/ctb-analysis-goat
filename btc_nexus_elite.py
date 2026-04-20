#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BTC NEXUS ELITE - AI-POWERED ANALYSIS WITH GROQ LLM
World-class Bitcoin analysis with intelligent commentary
Real-time market intelligence + AI synthesis
"""

import json
import urllib.request
import subprocess
import time
from datetime import datetime

# Import the elite analysis module
import sys
sys.path.insert(0, '/home/ubuntu')

# ============================================================================
# GROQ LLM INTEGRATION
# ============================================================================

def call_groq(messages, model="llama-3.1-70b-versatile", max_tokens=2000):
    """Call Groq API with fallback models"""
    try:
        key = open('/home/ubuntu/.groq_key').read().strip()
    except:
        print("[ERROR] Groq API key not found")
        return None
    
    models = [model, "llama-3.1-8b-instant", "mixtral-8x7b-32768"]
    
    for attempt_model in models:
        payload = json.dumps({
            "model": attempt_model,
            "max_tokens": max_tokens,
            "messages": messages,
            "temperature": 0.7,
        })
        
        try:
            result = subprocess.run([
                "curl", "-s", "-X", "POST",
                "https://api.groq.com/openai/v1/chat/completions",
                "-H", "Authorization: Bearer " + key,
                "-H", "Content-Type: application/json",
                "-d", payload
            ], capture_output=True, text=True, timeout=30)
            
            resp = json.loads(result.stdout)
            
            if "choices" in resp and resp["choices"]:
                return resp["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"[DEBUG] Model {attempt_model} failed: {e}")
            continue
    
    return None

def generate_ai_analysis(analysis_data):
    """Generate AI-powered analysis commentary"""
    
    analysis = analysis_data["analysis"]
    sentiment = analysis_data["sentiment"]
    futures = analysis_data["futures"]
    metadata = analysis_data["metadata"]
    
    # Build context for AI
    context = f"""
BITCOIN MARKET ANALYSIS DATA (UTC {datetime.utcnow().isoformat()}):

CURRENT SPOT MARKET:
- Price: ${metadata['price']:,.0f}
- 24h Change: {metadata['change_24h']:+.2f}%
- 7d Change: {metadata['change_7d']:+.2f}%
- Market Cap: ${metadata['market_cap']:,.0f}
- Volume 24h: ${metadata['volume_24h']:,.0f}

SENTIMENT:
- Fear & Greed: {sentiment['fear_greed_now']}/100 ({sentiment['fear_greed_label']})
- 7d Average: {sentiment['fear_greed_7d_avg']}/100

DERIVATIVES:
- Average Funding Rate: {futures['avg_funding_rate']:+.4f}%
- Open Interest: {futures['open_interest']:,.0f} BTC

SHORT-TERM (1m-1h):
"""
    
    for tf in ["1m", "5m", "15m", "1h"]:
        if tf in analysis:
            a = analysis[tf]
            context += f"- {tf}: Trend={a['trend']}, RSI={a['rsi']}, Strength={a['strength']}/100\n"
    
    context += """
MID-TERM (4h-1d):
"""
    
    for tf in ["4h", "1d"]:
        if tf in analysis:
            a = analysis[tf]
            context += f"- {tf}: Trend={a['trend']}, RSI={a['rsi']}, Strength={a['strength']}/100\n"
    
    context += """
LONG-TERM (1w+):
"""
    
    for tf in ["1w"]:
        if tf in analysis:
            a = analysis[tf]
            context += f"- {tf}: Trend={a['trend']}, RSI={a['rsi']}, Strength={a['strength']}/100\n"
    
    # System prompt for elite analysis
    system_prompt = """You are an elite Bitcoin trading analyst with 10+ years of experience. 
Your job is to provide actionable, precise, and professional market analysis.

ANALYSIS REQUIREMENTS:
1. Assess market structure and phases (accumulation, distribution, impulse, correction)
2. Identify key levels and support/resistance zones
3. Evaluate short-term, mid-term, and long-term trends independently
4. Provide trading edge assessment (probability of continuation vs reversal)
5. Give specific action recommendations (entry, exit, avoid)
6. Rate conviction on a scale of 1-10
7. Identify key risks and black swan scenarios
8. Compare current state to historical patterns

FORMAT YOUR ANALYSIS AS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 MARKET STRUCTURE
[Your analysis]

⚡ SHORT-TERM (Next 4-24 hours)
[Your analysis]

📈 MID-TERM (Next 1-7 days)
[Your analysis]

🎯 LONG-TERM (Next 1-3 months)
[Your analysis]

🎯 TRADING OPPORTUNITY
Entry: [Specific level]
Target: [Specific level]
Stop: [Specific level]
Risk/Reward: [Ratio]
Conviction: [X]/10
Risk: [Key risks]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Analyze this Bitcoin market data and provide your elite assessment:\n\n{context}"}
    ]
    
    print("[*] Calling Groq for AI analysis...")
    response = call_groq(messages, max_tokens=2500)
    
    return response

def send_telegram_chunked(message, token_file="/home/ubuntu/.tg_token", chat_id="6471807619"):
    """Send message to Telegram with chunking"""
    try:
        token = open(token_file).read().strip()
    except:
        print("[ERROR] Telegram token not found")
        return False
    
    chunks = [message[i:i+4000] for i in range(0, len(message), 4000)]
    
    for idx, chunk in enumerate(chunks):
        payload = json.dumps({
            "chat_id": chat_id,
            "text": chunk,
            "parse_mode": "HTML"
        })
        
        try:
            subprocess.run([
                "curl", "-s", "-X", "POST",
                f"https://api.telegram.org/bot{token}/sendMessage",
                "-H", "Content-Type: application/json",
                "-d", payload
            ], capture_output=True, timeout=10)
            
            if idx < len(chunks) - 1:
                time.sleep(0.5)
        except Exception as e:
            print(f"[ERROR] Telegram send failed: {e}")
            return False
    
    return True

# ============================================================================
# FETCH FUNCTIONS (from elite_analysis)
# ============================================================================

def fetch(url, timeout=10):
    """Fetch JSON data from URL"""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERROR] Fetch failed: {e}")
        return {}

def get_binance_klines(symbol, interval, limit=500):
    """Fetch candlestick data from Binance"""
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    data = fetch(url)
    if data:
        return [float(candle[4]) for candle in data]
    return []

def get_spot_data():
    """Fetch all spot market timeframe data"""
    data = {}
    for tf in ["1m", "5m", "15m", "1h", "4h", "1d", "1w"]:
        closes = get_binance_klines("BTCUSDT", tf, limit=500)
        data[tf] = closes
        time.sleep(0.1)
    return data

def get_futures_data():
    """Fetch derivatives market data"""
    try:
        funding = fetch("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=8")
        oi = fetch("https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT")
        premium = fetch("https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT")
        
        return {
            "funding_rates": [float(f.get("fundingRate", 0)) * 100 for f in funding] if funding else [],
            "open_interest": float(oi.get("openInterest", 0)) if oi else 0,
            "mark_price": float(premium.get("markPrice", 0)) if premium else 0,
        }
    except Exception as e:
        print(f"[ERROR] Futures data: {e}")
        return {}

def get_metadata():
    """Fetch current spot metadata"""
    data = fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true&include_7d_change=true&include_market_cap=true&include_24hr_vol=true")
    if data and "bitcoin" in data:
        btc = data["bitcoin"]
        return {
            "price": btc.get("usd", 0),
            "change_24h": btc.get("usd_24h_change", 0),
            "change_7d": btc.get("usd_7d_change", 0),
            "market_cap": btc.get("usd_market_cap", 0),
            "volume_24h": btc.get("usd_24h_vol", 0),
        }
    return {}

def get_fear_greed():
    """Fetch Fear & Greed Index"""
    data = fetch("https://api.alternative.me/fng/?limit=30")
    return data.get("data", []) if data else []

# ============================================================================
# INDICATOR CALCULATIONS (simplified from elite_analysis)
# ============================================================================

def rsi(prices, period=14):
    """Calculate RSI"""
    if len(prices) < period + 1:
        return None
    gains, losses = [], []
    for i in range(1, len(prices)):
        delta = prices[i] - prices[i-1]
        gains.append(max(delta, 0))
        losses.append(max(-delta, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100 if avg_gain > 0 else 50
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 1)

def ema(prices, period):
    """Calculate EMA"""
    if len(prices) < period:
        return None
    k = 2 / (period + 1)
    ema_val = prices[0]
    for price in prices[1:]:
        ema_val = price * k + ema_val * (1 - k)
    return round(ema_val, 2)

def trend_direction(prices):
    """Determine trend"""
    if len(prices) < 2:
        return "→"
    short = prices[-1]
    mid = prices[-5] if len(prices) >= 5 else prices[0]
    long = prices[-20] if len(prices) >= 20 else prices[0]
    if short > mid > long:
        return "📈 STRONG UP"
    elif short > mid:
        return "📈 UP"
    elif short < mid < long:
        return "📉 STRONG DOWN"
    elif short < mid:
        return "📉 DOWN"
    else:
        return "→ NEUTRAL"

def analyze_timeframe(prices, timeframe_name):
    """Analyze single timeframe"""
    if not prices or len(prices) < 20:
        return None
    current = prices[-1]
    prev = prices[0]
    change = round(((current - prev) / prev) * 100, 2) if prev else 0
    rsi_val = rsi(prices, 14)
    ema9 = ema(prices, 9) if len(prices) >= 9 else None
    ema21 = ema(prices, 21) if len(prices) >= 21 else None
    trend = trend_direction(prices)
    
    # Strength score
    strength = 50
    if rsi_val:
        if rsi_val > 70:
            strength -= 15
        elif rsi_val > 60:
            strength -= 5
        elif rsi_val < 30:
            strength += 15
        elif rsi_val < 40:
            strength += 5
    if "STRONG UP" in trend:
        strength += 15
    elif "UP" in trend:
        strength += 8
    elif "STRONG DOWN" in trend:
        strength -= 15
    elif "DOWN" in trend:
        strength -= 8
    
    return {
        "tf": timeframe_name,
        "price": current,
        "change": change,
        "rsi": rsi_val,
        "ema9": ema9,
        "ema21": ema21,
        "trend": trend,
        "strength": max(0, min(100, strength)),
    }

def generate_analysis_data(spot_data, futures_data, metadata, fear_greed):
    """Generate analysis data"""
    analysis = {}
    for tf, closes in spot_data.items():
        result = analyze_timeframe(closes, tf)
        if result:
            analysis[tf] = result
    
    fg_data = fear_greed[0] if fear_greed else {}
    fg_value = int(fg_data.get("value", 50))
    fg_label = fg_data.get("value_classification", "Neutral")
    fg_7d_avg = round(sum(int(d.get("value", 50)) for d in fear_greed[:7]) / min(7, len(fear_greed)), 0) if fear_greed else 50
    
    avg_funding = round(sum(futures_data.get("funding_rates", [])) / max(1, len(futures_data.get("funding_rates", []))), 4)
    
    return {
        "analysis": analysis,
        "metadata": metadata,
        "futures": {
            "avg_funding_rate": avg_funding,
            "open_interest": futures_data.get("open_interest", 0),
        },
        "sentiment": {
            "fear_greed_now": fg_value,
            "fear_greed_label": fg_label,
            "fear_greed_7d_avg": fg_7d_avg,
        },
        "timestamp": datetime.utcnow().isoformat() + " UTC"
    }

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run elite AI analysis"""
    print("[*] BTC Nexus Elite AI Analysis Starting...")
    
    print("[*] Fetching market data...")
    spot_data = get_spot_data()
    futures_data = get_futures_data()
    metadata = get_metadata()
    fear_greed = get_fear_greed()
    print("[✓] Market data fetched")
    
    print("[*] Generating technical analysis...")
    analysis_data = generate_analysis_data(spot_data, futures_data, metadata, fear_greed)
    print("[✓] Technical analysis complete")
    
    print("[*] Running Groq LLM synthesis...")
    ai_analysis = generate_ai_analysis(analysis_data)
    
    if not ai_analysis:
        print("[!] AI analysis failed")
        return
    
    # Format final message
    final_message = f"""
╔════════════════════════════════════════════════════════════════╗
║          🚀 BTC NEXUS ELITE - AI ANALYSIS REPORT 🚀           ║
║                  WORLD-CLASS BITCOIN INTELLIGENCE              ║
╚════════════════════════════════════════════════════════════════╝

⏰ Report Time: {analysis_data['timestamp']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 AI ELITE ANALYSIS:

{ai_analysis}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✨ End of Report ✨
"""
    
    print("\n" + final_message)
    
    print("[*] Sending to Telegram...")
    if send_telegram_chunked(final_message):
        print("[✓] Report sent successfully!")
    else:
        print("[!] Telegram send skipped")

if __name__ == "__main__":
    main()
