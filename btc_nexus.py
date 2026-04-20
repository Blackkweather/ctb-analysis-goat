
import subprocess, json, urllib.request, sys



def fetch(url):

    try:

        with urllib.request.urlopen(url, timeout=10) as r:

            return json.loads(r.read())

    except Exception as e:

        print("Fetch error:", e)

        return {}



def rsi(prices, p=14):

    gains, losses = [], []

    for i in range(1, len(prices)):

        d = prices[i] - prices[i-1]

        gains.append(max(d,0))

        losses.append(max(-d,0))

    if not gains:

        return 50

    ag = sum(gains[-p:]) / p

    al = sum(losses[-p:]) / p

    if al == 0:

        return 100

    if ag == 0:

        return 0

    return round(100 - 100/(1 + ag/al), 1)



def ema(prices, p):

    e = prices[0]

    k = 2/(p+1)

    for pr in prices[1:]:

        e = pr*k + e*(1-k)

    return round(e, 2)



def call_groq(messages, max_tokens=1500):

    try:

        key = open('/home/ubuntu/.groq_key').read().strip()

    except:

        return "ERROR: Missing Groq API key"



    models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]



    for model in models:

        payload = json.dumps({

            "model": model,

            "max_tokens": max_tokens,

            "messages": messages

        })



        result = subprocess.run([

            "curl","-s","-X","POST",

            "https://api.groq.com/openai/v1/chat/completions",

            "-H","Authorization: Bearer " + key,

            "-H","Content-Type: application/json",

            "-d", payload

        ], capture_output=True, text=True)



        try:

            resp = json.loads(result.stdout)

        except:

            continue



        if "choices" in resp:

            return resp["choices"][0]["message"]["content"]



    return "ERROR: All models failed"



def send_telegram(message):

    try:

        tg = open('/home/ubuntu/.tg_token').read().strip()

    except:

        print("Missing Telegram token")

        return



    chunks = [message[i:i+4000] for i in range(0, len(message), 4000)]



    for chunk in chunks:

        tg_payload = json.dumps({

            "chat_id": "6471807619",

            "text": chunk

        })



        subprocess.run([

            "curl","-s","-X","POST",

            "https://api.telegram.org/bot"+tg+"/sendMessage",

            "-H","Content-Type: application/json",

            "-d", tg_payload

        ], capture_output=True)



def get_market_data():

    p = fetch('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true&include_7d_change=true&include_market_cap=true&include_24hr_vol=true')

    fg = fetch('https://api.alternative.me/fng/?limit=7')

    btc_1h = fetch('https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=50')

    btc_4h = fetch('https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=4h&limit=50')

    btc_1d = fetch('https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=30')

    fund = fetch('https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=3')

    oi = fetch('https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT')



    btc = p.get('bitcoin', {})



    c1h = [float(k[4]) for k in btc_1h] if btc_1h else []

    c4h = [float(k[4]) for k in btc_4h] if btc_4h else []

    c1d = [float(k[4]) for k in btc_1d] if btc_1d else []



    v1h = [float(k[5]) for k in btc_1h] if btc_1h else []



    h1h = max([float(k[2]) for k in btc_1h]) if btc_1h else 0

    l1h = min([float(k[3]) for k in btc_1h]) if btc_1h else 0



    h4h = max([float(k[2]) for k in btc_4h[-10:]]) if btc_4h else 0

    l4h = min([float(k[3]) for k in btc_4h[-10:]]) if btc_4h else 0



    h1d = max([float(k[2]) for k in btc_1d[-7:]]) if btc_1d else 0

    l1d = min([float(k[3]) for k in btc_1d[-7:]]) if btc_1d else 0



    avg_vol = sum(v1h[-24:])/24 if len(v1h)>=24 else 0

    cur_vol = v1h[-1] if v1h else 0

    vol_ratio = round(cur_vol/avg_vol,2) if avg_vol else 0



    funding_rates = [float(f['fundingRate'])*100 for f in fund] if fund else [0]

    avg_funding = round(sum(funding_rates)/len(funding_rates),4)



    oi_val = float(oi.get('openInterest',0)) if oi else 0



    fear_vals = [int(d['value']) for d in fg.get('data',[])] if fg else []

    fear_now = fear_vals[0] if fear_vals else 0

    fear_7d_avg = round(sum(fear_vals)/len(fear_vals),1) if fear_vals else 0

    fear_label = fg.get('data',[{}])[0].get('value_classification','N/A') if fg else 'N/A'



    trend_1h = 'UP' if len(c1h)>1 and c1h[-1]>c1h[0] else 'DOWN'

    trend_4h = 'UP' if len(c4h)>1 and c4h[-1]>c4h[0] else 'DOWN'

    trend_1d = 'UP' if len(c1d)>1 and c1d[-1]>c1d[0] else 'DOWN'



    ema9 = ema(c1h, 9) if len(c1h)>=9 else 0

    ema21 = ema(c1h, 21) if len(c1h)>=21 else 0

    ema50 = ema(c1d, 50) if len(c1d)>=50 else 0



    price = btc.get('usd', 0)



    return {

        'price': price,

        'change_24h': round(btc.get('usd_24h_change',0),2),

        'change_7d': round(btc.get('usd_7d_change',0),2),

        'mcap': btc.get('usd_market_cap',0),

        'vol_24h': btc.get('usd_24h_vol',0),

        'rsi_1h': rsi(c1h) if len(c1h)>14 else 'N/A',

        'rsi_4h': rsi(c4h) if len(c4h)>14 else 'N/A',

        'rsi_1d': rsi(c1d) if len(c1d)>14 else 'N/A',

        'ema9': ema9,

        'ema21': ema21,

        'ema50': ema50,

        'ema_signal': 'BULLISH' if ema9>ema21 else 'BEARISH',

        'trend_1h': trend_1h,

        'trend_4h': trend_4h,

        'trend_1d': trend_1d,

        'range_1h': f"${l1h:,.0f}-${h1h:,.0f}",

        'range_4h': f"${l4h:,.0f}-${h4h:,.0f}",

        'range_7d': f"${l1d:,.0f}-${h1d:,.0f}",

        'vol_ratio': vol_ratio,

        'funding': avg_funding,

        'oi': round(oi_val,0),

        'fear_now': fear_now,

        'fear_7d_avg': fear_7d_avg,

        'fear_label': fear_label,

    }



def format_data(d):

    return f"""BTC/USD LIVE DATA:

Price: ${d['price']:,} | 24h: {d['change_24h']:+}% | 7d: {d['change_7d']:+}%

Volume ratio vs 24h avg: {d['vol_ratio']}x

RSI: 1H={d['rsi_1h']} 4H={d['rsi_4h']} 1D={d['rsi_1d']}

EMA: 9={d['ema9']:,} 21={d['ema21']:,} 50={d['ema50']:,} Signal={d['ema_signal']}

Trend: 1H={d['trend_1h']} 4H={d['trend_4h']} 1D={d['trend_1d']}

Ranges: 1H={d['range_1h']} | 4H={d['range_4h']} | 7D={d['range_7d']}

Derivatives: Funding={d['funding']:+}% | OI={d['oi']:,.0f} BTC

Fear&Greed: {d['fear_now']}/100 ({d['fear_label']}) | 7D avg={d['fear_7d_avg']}"""



SYSTEM = """You are ASI-NEXUS, an elite BTC/USD trading intelligence.

Be precise, decisive, and structured. Give actionable insights."""



d = get_market_data()

market_data = format_data(d)



messages = [

    {"role": "system", "content": SYSTEM},

    {"role": "user", "content": f"Run full BTC analysis:\n{market_data}"}

]



print("Running BTC Nexus...")

response = call_groq(messages)



if not response or "ERROR" in response:

    print("LLM failed:", response)

else:

    print(response)

    send_telegram(response)

    print("Sent to Telegram!")

