
# -*- coding: utf-8 -*-
import requests, json, time

from datetime import datetime



TELEGRAM_BOT_TOKEN = "8715542978:AAEe_WWOjE7ccJVGE5sIrIi9ilYJj9TKJ4U"

TELEGRAM_CHAT_ID = "6471807619"



def send_telegram(msg):

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"})



def get_klines(interval, limit=50):

    url = f"https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval={interval}&limit={limit}"

    data = requests.get(url, timeout=10).json()

    return [float(c[4]) for c in data]



def calc_rsi(closes, period=14):

    if len(closes) < period + 1:

        return None

    gains, losses = [], []

    for i in range(1, len(closes)):

        d = closes[i] - closes[i-1]

        gains.append(max(d, 0))

        losses.append(max(-d, 0))

    avg_gain = sum(gains[-period:]) / period

    avg_loss = sum(losses[-period:]) / period

    if avg_loss == 0:

        return 100

    rs = avg_gain / avg_loss

    return round(100 - (100 / (1 + rs)), 1)



def rsi_label(v):

    if v is None: return "N/A"

    if v >= 70: return f"{v} OB"

    if v <= 30: return f"{v} OS"

    return str(v)



def calc_ema(closes, period):

    k = 2 / (period + 1)

    ema = closes[0]

    for c in closes[1:]:

        ema = c * k + ema * (1 - k)

    return round(ema, 0)



def trend_arrow(closes):

    if len(closes) < 3: return "➡"

    if closes[-1] > closes[-3]: return "▲"

    if closes[-1] < closes[-3]: return "▼"

    return "➡"



def get_trend(interval, limit=5):

    try:

        closes = get_klines(interval, limit)

        return trend_arrow(closes)

    except:

        return "?"



def signal(rsi_val, trend):

    if rsi_val and rsi_val < 35 and trend == "▲": return "BUY"

    if rsi_val and rsi_val > 65 and trend == "▼": return "SELL"

    return "WAIT"



def main():

    try:

        ticker = requests.get("https://api.binance.com/api/v3/ticker/24hr?symbol=BTCUSDT", timeout=10).json()

        price = float(ticker["lastPrice"])

        change_24h = float(ticker["priceChangePercent"])

        volume_24h = float(ticker["volume"])



        try:

            cg = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_7d_change=true", timeout=10).json()

            change_7d = round(cg["bitcoin"]["usd_7d_change"], 2)

        except:

            change_7d = 0.0



        try:

            fng_data = requests.get("https://api.alternative.me/fng/?limit=7", timeout=10).json()["data"]

            fng_now = int(fng_data[0]["value"])

            fng_label = fng_data[0]["value_classification"]

            fng_7d_avg = round(sum(int(x["value"]) for x in fng_data) / len(fng_data), 0)

        except:

            fng_now, fng_label, fng_7d_avg = 50, "Neutral", 50



        futures = requests.get("https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT", timeout=10).json()

        funding = round(float(futures["lastFundingRate"]) * 100, 4)



        try:

            oi_data = requests.get("https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT", timeout=10).json()

            oi_btc = round(float(oi_data["openInterest"]), 0)

        except:

            oi_btc = 0



        closes_1h = get_klines("1h", 50)

        closes_4h = get_klines("4h", 50)

        closes_1d = get_klines("1d", 50)



        rsi_1h = calc_rsi(closes_1h)

        rsi_4h = calc_rsi(closes_4h)

        rsi_1d = calc_rsi(closes_1d)



        ema9  = calc_ema(closes_1h, 9)

        ema21 = calc_ema(closes_1h, 21)

        ema_signal = "������BULL" if ema9 > ema21 else "������BEAR"



        tr = {

            "1m":  get_trend("1m"),

            "3m":  get_trend("3m"),

            "5m":  get_trend("5m"),

            "15m": get_trend("15m"),

            "30m": get_trend("30m"),

            "1h":  get_trend("1h"),

            "4h":  get_trend("4h"),

            "1d":  get_trend("1d"),

            "1w":  get_trend("1w"),

            "1M":  get_trend("1M"),

        }



        try:

            tr["10m"] = trend_arrow(get_klines("5m", 4))

        except:

            tr["10m"] = "?"

        try:

            tr["3M"] = trend_arrow(get_klines("1M", 4))

        except:

            tr["3M"] = "?"

        try:

            tr["6M"] = trend_arrow(get_klines("1M", 7))

        except:

            tr["6M"] = "?"

        try:

            tr["1Y"] = trend_arrow(get_klines("1w", 54))

        except:

            tr["1Y"] = "?"

        try:

            tr["3Y"] = trend_arrow(get_klines("1w", 157))

        except:

            tr["3Y"] = "?"



        sig_1h = signal(rsi_1h, tr["1h"])

        sig_4h = signal(rsi_4h, tr["4h"])

        sig_1d = signal(rsi_1d, tr["1d"])



        alerts = []

        if rsi_1h and rsi_1h > 70: alerts.append(f"⚠️ RSI 1h overbought ({rsi_1h})")

        if rsi_1h and rsi_1h < 30: alerts.append(f"⚠️ RSI 1h oversold ({rsi_1h})")

        if rsi_4h and rsi_4h > 70: alerts.append(f"⚠️ RSI 4h overbought ({rsi_4h})")

        if rsi_4h and rsi_4h < 30: alerts.append(f"⚠️ RSI 4h oversold ({rsi_4h})")

        if rsi_1d and rsi_1d > 70: alerts.append(f"⚠️ RSI 1D overbought ({rsi_1d})")

        if rsi_1d and rsi_1d < 30: alerts.append(f"⚠️ RSI 1D oversold ({rsi_1d})")

        if abs(funding) > 0.05:    alerts.append(f"⚠️ Extreme funding: {funding}%")

        alert_text = "\n".join(alerts) if alerts else "✅ No alerts."



        now = datetime.utcnow().strftime("%H:%M UTC")

        p24 = ("+" if change_24h >= 0 else "") + str(round(change_24h, 2))

        p7d = ("+" if change_7d  >= 0 else "") + str(change_7d)



        msg = f"""━━━━━━━━━━━━━━━━━━━━━

������ BTC/USD — LIVE ANALYSIS  {now}

━━━━━━━━━━━━━━━━━━━━━

������ Price: ${price:,.0f}

������ 24h: {p24}% | 7d: {p7d}%

������ Volume: {volume_24h:,.0f} BTC

������ Fear&Greed: {fng_now}/100 ({fng_label}) | 7D avg: {int(fng_7d_avg)}

━━━━━━━━━━━━━━━━━━━━━

������ TREND MATRIX

━━━━━━━━━━━━━━━━━━━━━

1m:  {tr['1m']} | 3m:  {tr['3m']} | 5m:  {tr['5m']}

10m: {tr['10m']} | 15m: {tr['15m']} | 30m: {tr['30m']}

1h:  {tr['1h']} | 4h:  {tr['4h']} | 1D:  {tr['1d']}

1W:  {tr['1w']} | 1M:  {tr['1M']} | 3M:  {tr['3M']}

6M:  {tr['6M']} | 1Y:  {tr['1Y']} | 3Y:  {tr['3Y']}

━━━━━━━━━━━━━━━━━━━━━

������ RSI

━━━━━━━━━━━━━━━━━━━━━

1h: {rsi_label(rsi_1h)} | 4h: {rsi_label(rsi_4h)} | 1D: {rsi_label(rsi_1d)}

������ EMA  9: ${ema9:,.0f} | 21: ${ema21:,.0f} | Signal: {ema_signal}

������ DERIVATIVES  Funding: {funding}% | OI: {oi_btc:,.0f} BTC

━━━━━━━━━━━━━━━━━━━━━

������ ALERTS

━━━━━━━━━━━━━━━━━━━━━

{alert_text}

━━━━━━━━━━━━━━━━━━━━━

������ SIGNAL

━━━━━━━━━━━━━━━━━━━━━

⚡ SHORT (1h): {sig_1h} — RSI {rsi_label(rsi_1h)}, trend {tr['1h']}

������ MED   (4h): {sig_4h} — RSI {rsi_label(rsi_4h)}, trend {tr['4h']}

������ LONG  (1D+): {sig_1d} — RSI {rsi_label(rsi_1d)}, trend {tr['1d']}

━━━━━━━━━━━━━━━━━━━━━

⚠️ Not financial advice"""



        send_telegram(msg)

        print("✅ Sent successfully")



    except Exception as e:

        print(f"❌ Error: {e}")

        send_telegram(f"⚠️ BTC script error: {e}")



main()

