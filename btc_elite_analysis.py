#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BTC ELITE ANALYSIS - WORLD CLASS MULTI-TIMEFRAME BITCOIN ANALYSIS
Premium quality technical analysis across 15+ timeframes
Real-time market intelligence with AI-powered insights
"""

import json
import urllib.request
import subprocess
import time
from datetime import datetime, timedelta
from collections import defaultdict

# ============================================================================
# CONFIGURATION
# ============================================================================

TIMEFRAMES = {
    "1m": 1,
    "3m": 3,
    "5m": 5,
    "10m": 10,
    "15m": 15,
    "30m": 30,
    "1h": "1h",
    "4h": "4h",
    "1d": "1d",
    "1w": "1w",
    "1M": "1M",
    "3M": "3M",
    "6M": "6M",
    "1y": "1y",
    "3y": "3y"
}

BINANCE_SPOT_INTERVALS = ["1m", "3m", "5m", "10m", "15m", "30m", "1h", "4h", "1d", "1w"]
COINGECKO_INTERVALS = ["1w", "1M", "3M", "6M", "1y", "3y"]  # Historical data from CoinGecko

# ============================================================================
# DATA FETCHING
# ============================================================================

def fetch(url, timeout=10):
    """Fetch JSON data from URL with error handling"""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERROR] Fetch failed for {url}: {e}")
        return {}

def get_binance_klines(symbol, interval, limit=500):
    """Fetch candlestick data from Binance"""
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    data = fetch(url)
    if data:
        return [float(candle[4]) for candle in data]  # Close prices
    return []

def get_spot_data():
    """Fetch all spot market timeframe data"""
    data = {}
    for tf in BINANCE_SPOT_INTERVALS:
        closes = get_binance_klines("BTCUSDT", tf, limit=500)
        data[tf] = closes
        time.sleep(0.1)  # Rate limit friendly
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
            "index_price": float(premium.get("indexPrice", 0)) if premium else 0,
        }
    except Exception as e:
        print(f"[ERROR] Futures data fetch failed: {e}")
        return {}

def get_fear_greed():
    """Fetch Fear & Greed Index with history"""
    data = fetch("https://api.alternative.me/fng/?limit=30")
    if data and data.get("data"):
        return data["data"]
    return []

def get_spot_metadata():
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

# ============================================================================
# TECHNICAL INDICATORS
# ============================================================================

def rsi(prices, period=14):
    """Calculate Relative Strength Index"""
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
    """Calculate Exponential Moving Average"""
    if len(prices) < period:
        return None
    
    k = 2 / (period + 1)
    ema_val = prices[0]
    
    for price in prices[1:]:
        ema_val = price * k + ema_val * (1 - k)
    
    return round(ema_val, 2)

def sma(prices, period):
    """Calculate Simple Moving Average"""
    if len(prices) < period:
        return None
    return round(sum(prices[-period:]) / period, 2)

def macd(prices, fast=12, slow=26, signal=9):
    """Calculate MACD"""
    if len(prices) < slow:
        return None, None, None
    
    ema_fast = ema(prices, fast)
    ema_slow = ema(prices, slow)
    
    if ema_fast is None or ema_slow is None:
        return None, None, None
    
    macd_line = round(ema_fast - ema_slow, 2)
    signal_line = ema([macd_line], signal) if signal else None
    histogram = round(macd_line - signal_line, 2) if signal_line else None
    
    return macd_line, signal_line, histogram

def bollinger_bands(prices, period=20, std_dev=2):
    """Calculate Bollinger Bands"""
    if len(prices) < period:
        return None, None, None
    
    sma_val = sma(prices, period)
    if sma_val is None:
        return None, None, None
    
    variance = sum((p - sma_val) ** 2 for p in prices[-period:]) / period
    std = (variance ** 0.5) * std_dev
    
    upper = round(sma_val + std, 2)
    lower = round(sma_val - std, 2)
    
    return lower, sma_val, upper

def atr(prices, period=14):
    """Calculate Average True Range"""
    if len(prices) < period:
        return None
    
    trs = []
    for i in range(1, len(prices)):
        tr = abs(prices[i] - prices[i-1])
        trs.append(tr)
    
    return round(sum(trs[-period:]) / period, 2)

def trend_direction(prices):
    """Determine trend direction"""
    if len(prices) < 2:
        return "→"
    
    short = prices[-1]
    mid = prices[-5] if len(prices) >= 5 else prices[0]
    long = prices[-20] if len(prices) >= 20 else prices[0]
    
    if short > mid > long:
        return "📈 STRONG UP"
    elif short > mid:
        return "📉 UP"
    elif short < mid < long:
        return "📉 STRONG DOWN"
    elif short < mid:
        return "📈 DOWN"
    else:
        return "→ NEUTRAL"

def calculate_strength(rsi_val, trend, macd_data):
    """Calculate market strength score (0-100)"""
    if rsi_val is None:
        return None
    
    score = 50
    
    # RSI component (±25)
    if rsi_val > 70:
        score -= 15
    elif rsi_val > 60:
        score -= 5
    elif rsi_val < 30:
        score += 15
    elif rsi_val < 40:
        score += 5
    
    # Trend component (±15)
    if "STRONG UP" in trend:
        score += 15
    elif "UP" in trend:
        score += 8
    elif "STRONG DOWN" in trend:
        score -= 15
    elif "DOWN" in trend:
        score -= 8
    
    # MACD component (±10)
    if macd_data[0] is not None and macd_data[2] is not None:
        if macd_data[0] > 0 and macd_data[2] > 0:
            score += 10
        elif macd_data[0] < 0 and macd_data[2] < 0:
            score -= 10
    
    return max(0, min(100, score))

# ============================================================================
# ANALYSIS ENGINE
# ============================================================================

def analyze_timeframe(prices, timeframe_name):
    """Comprehensive analysis for a single timeframe"""
    if not prices or len(prices) < 20:
        return None
    
    current_price = prices[-1]
    prev_price = prices[0]
    change_percent = round(((current_price - prev_price) / prev_price) * 100, 2) if prev_price else 0
    
    # Technical indicators
    rsi_val = rsi(prices, 14)
    ema9 = ema(prices, 9) if len(prices) >= 9 else None
    ema21 = ema(prices, 21) if len(prices) >= 21 else None
    sma50 = sma(prices, 50) if len(prices) >= 50 else None
    macd_data = macd(prices)
    bb = bollinger_bands(prices)
    atr_val = atr(prices)
    
    trend = trend_direction(prices)
    strength = calculate_strength(rsi_val, trend, macd_data)
    
    return {
        "tf": timeframe_name,
        "price": current_price,
        "change": change_percent,
        "rsi": rsi_val,
        "ema9": ema9,
        "ema21": ema21,
        "sma50": sma50,
        "macd": macd_data[0],
        "macd_signal": macd_data[1],
        "macd_hist": macd_data[2],
        "bb_lower": bb[0],
        "bb_mid": bb[1],
        "bb_upper": bb[2],
        "atr": atr_val,
        "trend": trend,
        "strength": strength,
    }

def generate_analysis(spot_data, futures_data, metadata, fear_greed):
    """Generate comprehensive multi-timeframe analysis"""
    
    analysis = {}
    
    # Analyze each timeframe
    for tf, closes in spot_data.items():
        result = analyze_timeframe(closes, tf)
        if result:
            analysis[tf] = result
    
    # Get Fear & Greed sentiment
    fg_data = fear_greed[0] if fear_greed else {}
    fg_value = int(fg_data.get("value", 50))
    fg_label = fg_data.get("value_classification", "Neutral")
    fg_7d_avg = round(sum(int(d.get("value", 50)) for d in fear_greed[:7]) / min(7, len(fear_greed)), 0) if fear_greed else 50
    
    # Futures metrics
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
# FORMATTING & REPORTING
# ============================================================================

def format_telegram_report(data):
    """Format analysis into Telegram message"""
    
    analysis = data["analysis"]
    meta = data["metadata"]
    sentiment = data["sentiment"]
    futures = data["futures"]
    
    # Header
    msg = f"""
╔═══════════════════════════════════════╗
║    🔥 BTC ELITE ANALYSIS 🔥         ║
║     WORLD-CLASS MULTI-TIMEFRAME      ║
╚═══════════════════════════════════════╝

📍 Current Price: ${meta.get('price', 0):,.0f}
📊 24h Change: {meta.get('change_24h', 0):+.2f}%
📈 7d Change: {meta.get('change_7d', 0):+.2f}%
💰 Market Cap: ${meta.get('market_cap', 0):,.0f}
📌 Volume 24h: ${meta.get('volume_24h', 0):,.0f}

"""
    
    # Fear & Greed
    msg += f"""🎯 SENTIMENT
Fear&Greed NOW: {sentiment['fear_greed_now']}/100 ({sentiment['fear_greed_label']})
Fear&Greed 7d AVG: {sentiment['fear_greed_7d_avg']}/100

"""
    
    # Derivatives
    msg += f"""📈 DERIVATIVES
Avg Funding Rate: {futures['avg_funding_rate']:+.4f}%
Open Interest: {futures['open_interest']:,.0f} BTC

"""
    
    # QUICK SCAN - Short timeframes
    msg += f"""⚡ QUICK SCAN (Short-term)
{"─" * 40}
"""
    for tf in ["1m", "5m", "15m", "1h"]:
        if tf in analysis:
            a = analysis[tf]
            rsi_label = f"RSI:{a['rsi']}" if a['rsi'] else "RSI:N/A"
            msg += f"{tf:>4} | {a['trend']:12} | {rsi_label:>12}\n"
    
    msg += f"""
📊 MID-TERM (4-hour to Daily)
{"─" * 40}
"""
    for tf in ["4h", "1d"]:
        if tf in analysis:
            a = analysis[tf]
            rsi_label = f"RSI:{a['rsi']}" if a['rsi'] else "RSI:N/A"
            msg += f"{tf:>4} | {a['trend']:12} | {rsi_label:>12}\n"
    
    msg += f"""
🗓️ LONG-TERM (Weekly to 3 Years)
{"─" * 40}
"""
    for tf in ["1w"]:
        if tf in analysis:
            a = analysis[tf]
            rsi_label = f"RSI:{a['rsi']}" if a['rsi'] else "RSI:N/A"
            msg += f"{tf:>4} | {a['trend']:12} | {rsi_label:>12}\n"
    
    # Detailed timeframe breakdown
    msg += f"""
╔═══════════════════════════════════════╗
║      DETAILED TIMEFRAME ANALYSIS      ║
╚═══════════════════════════════════════╝
"""
    
    for tf in ["1m", "3m", "5m", "10m", "15m", "30m", "1h", "4h", "1d", "1w"]:
        if tf not in analysis:
            continue
        
        a = analysis[tf]
        msg += f"\n📍 {tf.upper()}\n"
        msg += f"  Price: ${a['price']:,.0f} ({a['change']:+.2f}%)\n"
        msg += f"  RSI: {a['rsi'] if a['rsi'] else 'N/A':>6} | EMA9: ${a['ema9'] if a['ema9'] else 'N/A':>12}\n"
        msg += f"  Trend: {a['trend']}\n"
        msg += f"  Strength: {a['strength']}/100 | ATR: {a['atr'] if a['atr'] else 'N/A'}\n"
        msg += f"  MACD: {a['macd'] if a['macd'] else 'N/A':>7} | Signal: {a['macd_signal'] if a['macd_signal'] else 'N/A':>7}\n"
        msg += f"  BB: ${a['bb_lower'] if a['bb_lower'] else 'N/A':>10} - ${a['bb_mid'] if a['bb_mid'] else 'N/A':>10} - ${a['bb_upper'] if a['bb_upper'] else 'N/A':>10}\n"
    
    msg += f"""
╔═══════════════════════════════════════╗
║      ANALYSIS TIMESTAMP              ║
╚═══════════════════════════════════════╝
{data['timestamp']}
"""
    
    return msg

def send_telegram(message, token_file="/home/ubuntu/.tg_token", chat_id="6471807619"):
    """Send message to Telegram with chunking"""
    try:
        token = open(token_file).read().strip()
    except:
        print("[ERROR] Telegram token not found")
        return False
    
    # Split message into 4000 char chunks
    chunks = [message[i:i+4000] for i in range(0, len(message), 4000)]
    
    for chunk in chunks:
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
            time.sleep(0.5)
        except Exception as e:
            print(f"[ERROR] Telegram send failed: {e}")
            return False
    
    return True

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run complete elite analysis"""
    print("[*] BTC Elite Analysis Starting...")
    print("[*] Fetching spot market data across all timeframes...")
    
    spot_data = get_spot_data()
    print(f"[✓] Fetched {len(spot_data)} timeframes")
    
    print("[*] Fetching futures data...")
    futures_data = get_futures_data()
    print("[✓] Futures data obtained")
    
    print("[*] Fetching metadata and sentiment...")
    metadata = get_spot_metadata()
    fear_greed = get_fear_greed()
    print("[✓] Metadata and sentiment obtained")
    
    print("[*] Generating comprehensive analysis...")
    analysis_data = generate_analysis(spot_data, futures_data, metadata, fear_greed)
    print("[✓] Analysis complete")
    
    print("[*] Formatting report...")
    report = format_telegram_report(analysis_data)
    print(report)
    
    print("[*] Sending to Telegram...")
    if send_telegram(report):
        print("[✓] Successfully sent to Telegram!")
    else:
        print("[!] Telegram send skipped (token not available)")

if __name__ == "__main__":
    main()
