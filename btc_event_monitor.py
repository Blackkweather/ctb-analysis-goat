#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BTC EVENT MONITOR - Real-time Event Tracking System
Monitors API events: Tweets, whale transfers, on-chain activity, news
Compares old events vs current events with real-time alerts
"""

import json
import urllib.request
import subprocess
import time
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib

# ============================================================================
# EVENT DATA STORAGE (In-memory + Local File Backup)
# ============================================================================

EVENTS_STORAGE_FILE = "/tmp/btc_events_history.json"

class EventStorage:
    """Manage event history"""
    
    def __init__(self):
        self.events = defaultdict(list)
        self.load_history()
    
    def load_history(self):
        """Load event history from file"""
        try:
            with open(EVENTS_STORAGE_FILE, 'r') as f:
                data = json.load(f)
                self.events = defaultdict(list, data)
        except FileNotFoundError:
            self.events = defaultdict(list)
    
    def save_history(self):
        """Save event history to file"""
        try:
            with open(EVENTS_STORAGE_FILE, 'w') as f:
                json.dump(dict(self.events), f, indent=2)
        except Exception as e:
            print(f"[ERROR] Failed to save history: {e}")
    
    def add_event(self, event_type, event_data):
        """Add new event to storage"""
        event_data['timestamp'] = datetime.utcnow().isoformat()
        self.events[event_type].append(event_data)
        self.save_history()
    
    def get_events(self, event_type, hours=24):
        """Get events from last N hours"""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return [e for e in self.events.get(event_type, []) 
                if datetime.fromisoformat(e['timestamp']) > cutoff]
    
    def get_latest_event(self, event_type):
        """Get most recent event"""
        events = self.events.get(event_type, [])
        return events[-1] if events else None

# ============================================================================
# API FETCHING
# ============================================================================

def fetch_json(url, timeout=10, headers=None):
    """Fetch JSON from URL"""
    try:
        req = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERROR] Fetch failed for {url}: {e}")
        return {}

def fetch_with_auth(url, auth_token, timeout=10):
    """Fetch with Bearer token"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    return fetch_json(url, timeout, headers)

# ============================================================================
# EVENT SOURCES: TWITTER / SOCIAL
# ============================================================================

class TwitterEventMonitor:
    """Monitor Bitcoin mentions on Twitter/X"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or self._load_twitter_key()
        self.base_url = "https://api.twitter.com/2"
    
    def _load_twitter_key(self):
        """Load Twitter API key from file"""
        try:
            return open('/home/ubuntu/.twitter_api_key').read().strip()
        except:
            return None
    
    def get_bitcoin_tweets(self, limit=10):
        """Fetch recent Bitcoin mentions on Twitter"""
        if not self.api_key:
            return self._get_reddit_posts()  # Fallback to Reddit
        
        try:
            # Twitter API v2 search endpoint
            query = "(bitcoin OR BTC OR Bitcoin) -is:retweet"
            url = f"{self.base_url}/tweets/search/recent?query={query}&max_results={limit}&tweet.fields=created_at,public_metrics,author_id&user.fields=username,verified"
            
            tweets = fetch_with_auth(url, self.api_key)
            
            events = []
            if "data" in tweets:
                for tweet in tweets["data"]:
                    events.append({
                        "type": "tweet",
                        "text": tweet.get("text", ""),
                        "likes": tweet.get("public_metrics", {}).get("like_count", 0),
                        "retweets": tweet.get("public_metrics", {}).get("retweet_count", 0),
                        "created_at": tweet.get("created_at", ""),
                        "id": tweet.get("id", "")
                    })
            
            return events
        except Exception as e:
            print(f"[ERROR] Twitter fetch failed: {e}")
            return self._get_reddit_posts()
    
    def _get_reddit_posts(self):
        """Fallback: Get Bitcoin discussion from Reddit API"""
        try:
            url = "https://www.reddit.com/r/Bitcoin/top.json?t=day&limit=10"
            headers = {"User-Agent": "BTCMonitor/1.0"}
            data = fetch_json(url, headers=headers)
            
            events = []
            if "data" in data and "children" in data["data"]:
                for post in data["data"]["children"]:
                    post_data = post.get("data", {})
                    events.append({
                        "type": "reddit_post",
                        "title": post_data.get("title", ""),
                        "text": post_data.get("selftext", "")[:200],
                        "score": post_data.get("score", 0),
                        "comments": post_data.get("num_comments", 0),
                        "created_at": datetime.fromtimestamp(post_data.get("created_utc", 0)).isoformat(),
                        "url": post_data.get("url", "")
                    })
            
            return events
        except Exception as e:
            print(f"[ERROR] Reddit fetch failed: {e}")
            return []

# ============================================================================
# EVENT SOURCES: ON-CHAIN ACTIVITY
# ============================================================================

class OnChainEventMonitor:
    """Monitor on-chain Bitcoin activity (whale transfers, etc)"""
    
    def get_large_transfers(self, min_btc=100):
        """Fetch large Bitcoin transfers"""
        try:
            # Using blockchain.com API
            url = "https://blockchain.info/ticker"
            ticker = fetch_json(url)
            
            # Get recent large transactions from blockchain
            # Note: blockchain.com free API has limitations
            # This is a simplified version
            
            events = []
            
            # Simulate large transfer detection
            # In production, use Glassnode, Santiment, or similar
            
            return events
        except Exception as e:
            print(f"[ERROR] On-chain fetch failed: {e}")
            return []
    
    def get_whale_activity(self):
        """Get whale wallet activity"""
        try:
            # Using Glassnode API (requires key)
            # Fallback: Use public blockchain data
            
            events = []
            
            # Check for large UTXO movements
            # Monitor whale wallets
            
            return events
        except Exception as e:
            print(f"[ERROR] Whale activity fetch failed: {e}")
            return []
    
    def get_exchange_flows(self):
        """Get Bitcoin exchange inflow/outflow data"""
        try:
            # Exchange netflow can indicate accumulation vs distribution
            # Using blockchain analysis APIs
            
            events = []
            
            return events
        except Exception as e:
            print(f"[ERROR] Exchange flow fetch failed: {e}")
            return []

# ============================================================================
# EVENT SOURCES: NEWS & ANNOUNCEMENTS
# ============================================================================

class NewsEventMonitor:
    """Monitor Bitcoin news and announcements"""
    
    def get_crypto_news(self, limit=10):
        """Fetch Bitcoin news from multiple sources"""
        events = []
        
        # Source 1: CoinDesk API (free tier available)
        try:
            url = "https://feeds.bloomberg.com/markets/news.rss"
            # Parse RSS feed for Bitcoin mentions
            # Simplified version
        except:
            pass
        
        # Source 2: CryptoPanic API
        try:
            api_key = self._load_cryptopanic_key()
            if api_key:
                url = f"https://cryptopanic.com/api/v1/posts/?auth_token={api_key}&currencies=BTC&kind=news"
                data = fetch_json(url)
                
                if "results" in data:
                    for post in data["results"][:limit]:
                        events.append({
                            "type": "news",
                            "title": post.get("title", ""),
                            "source": post.get("source", {}).get("title", ""),
                            "url": post.get("url", ""),
                            "votes": {
                                "positive": post.get("votes", {}).get("positive", 0),
                                "negative": post.get("votes", {}).get("negative", 0)
                            },
                            "created_at": post.get("created_at", "")
                        })
        except:
            pass
        
        # Source 3: Messari API
        try:
            url = "https://data.messari.io/api/v2/news?asset_slugs=bitcoin"
            data = fetch_json(url)
            
            if "data" in data:
                for article in data["data"][:limit]:
                    events.append({
                        "type": "news",
                        "title": article.get("title", ""),
                        "source": "Messari",
                        "url": article.get("content_url", ""),
                        "created_at": article.get("created_at", "")
                    })
        except:
            pass
        
        return events
    
    def _load_cryptopanic_key(self):
        """Load CryptoPanic API key"""
        try:
            return open('/home/ubuntu/.cryptopanic_key').read().strip()
        except:
            return None

# ============================================================================
# EVENT SOURCES: MARKET METRICS
# ============================================================================

class MarketEventMonitor:
    """Monitor significant market events and metrics"""
    
    def get_price_events(self, price_change_threshold=2.0):
        """Detect significant price movements"""
        try:
            data = fetch_json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true&include_7d_change=true")
            
            if not data or "bitcoin" not in data:
                return []
            
            btc = data["bitcoin"]
            change_24h = btc.get("usd_24h_change", 0)
            change_7d = btc.get("usd_7d_change", 0)
            
            events = []
            
            if abs(change_24h) > price_change_threshold:
                events.append({
                    "type": "price_movement",
                    "direction": "UP" if change_24h > 0 else "DOWN",
                    "magnitude": abs(change_24h),
                    "timeframe": "24h",
                    "severity": "HIGH" if abs(change_24h) > 5 else "MEDIUM"
                })
            
            if abs(change_7d) > price_change_threshold * 2:
                events.append({
                    "type": "price_movement",
                    "direction": "UP" if change_7d > 0 else "DOWN",
                    "magnitude": abs(change_7d),
                    "timeframe": "7d",
                    "severity": "HIGH" if abs(change_7d) > 10 else "MEDIUM"
                })
            
            return events
        except Exception as e:
            print(f"[ERROR] Price event fetch failed: {e}")
            return []
    
    def get_volume_spikes(self, threshold=1.5):
        """Detect volume spikes"""
        try:
            # Get current volume vs average
            data = fetch_json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_vol=true&include_market_cap=true")
            
            if not data or "bitcoin" not in data:
                return []
            
            btc = data["bitcoin"]
            vol_24h = btc.get("usd_24h_vol", 0)
            mcap = btc.get("usd_market_cap", 0)
            
            vol_to_mcap_ratio = vol_24h / mcap if mcap > 0 else 0
            
            events = []
            if vol_to_mcap_ratio > 0.1:  # High volume relative to market cap
                events.append({
                    "type": "volume_spike",
                    "volume": vol_24h,
                    "ratio": round(vol_to_mcap_ratio, 4),
                    "severity": "HIGH" if vol_to_mcap_ratio > 0.15 else "MEDIUM"
                })
            
            return events
        except Exception as e:
            print(f"[ERROR] Volume spike fetch failed: {e}")
            return []
    
    def get_fear_greed_events(self):
        """Detect Fear & Greed Index changes"""
        try:
            data = fetch_json("https://api.alternative.me/fng/?limit=2")
            
            if not data or "data" not in data or len(data["data"]) < 2:
                return []
            
            current = int(data["data"][0]["value"])
            previous = int(data["data"][1]["value"])
            change = current - previous
            
            events = []
            
            # Detect sentiment shift
            if change > 15:
                events.append({
                    "type": "sentiment_shift",
                    "direction": "MORE_GREED",
                    "change": change,
                    "current": current,
                    "label": data["data"][0]["value_classification"]
                })
            elif change < -15:
                events.append({
                    "type": "sentiment_shift",
                    "direction": "MORE_FEAR",
                    "change": abs(change),
                    "current": current,
                    "label": data["data"][0]["value_classification"]
                })
            
            # Detect extremes
            if current > 75:
                events.append({
                    "type": "extreme_greed",
                    "level": current,
                    "label": data["data"][0]["value_classification"]
                })
            elif current < 25:
                events.append({
                    "type": "extreme_fear",
                    "level": current,
                    "label": data["data"][0]["value_classification"]
                })
            
            return events
        except Exception as e:
            print(f"[ERROR] Fear/Greed fetch failed: {e}")
            return []

# ============================================================================
# EVENT COMPARISON & ANALYSIS
# ============================================================================

class EventAnalyzer:
    """Compare old events vs current events"""
    
    def __init__(self, storage):
        self.storage = storage
    
    def compare_events(self, event_type, hours=24):
        """Compare current events with historical data"""
        
        current = self.storage.get_events(event_type, hours=0.5)  # Last 30 min
        historical = self.storage.get_events(event_type, hours=hours)
        
        analysis = {
            "type": event_type,
            "current_count": len(current),
            "historical_count": len(historical),
            "trend": "INCREASING" if len(current) > 0 else "STABLE",
            "current_events": current[-5:] if current else [],  # Last 5
            "historical_summary": f"{len(historical)} events in last {hours}h"
        }
        
        return analysis
    
    def detect_anomalies(self, event_type):
        """Detect unusual event activity"""
        
        recent = self.storage.get_events(event_type, hours=1)
        older = self.storage.get_events(event_type, hours=24)
        
        anomalies = []
        
        if len(recent) > len(older) / 12:  # Unusual spike (more than 12x)
            anomalies.append({
                "type": "spike",
                "event_category": event_type,
                "recent_count": len(recent),
                "normal_rate": len(older) / 24,
                "multiplier": round(len(recent) / (len(older) / 24) if len(older) > 0 else 0, 2)
            })
        
        return anomalies

# ============================================================================
# REAL-TIME EVENT MONITORING ENGINE
# ============================================================================

class BtcEventMonitor:
    """Main event monitoring engine"""
    
    def __init__(self):
        self.storage = EventStorage()
        self.analyzer = EventAnalyzer(self.storage)
        
        self.twitter = TwitterEventMonitor()
        self.onchain = OnChainEventMonitor()
        self.news = NewsEventMonitor()
        self.market = MarketEventMonitor()
        
        self.event_sources = {
            "twitter": self.twitter.get_bitcoin_tweets,
            "onchain": self.onchain.get_whale_activity,
            "news": self.news.get_crypto_news,
            "price_movements": self.market.get_price_events,
            "volume_spikes": self.market.get_volume_spikes,
            "sentiment_shifts": self.market.get_fear_greed_events,
        }
    
    def scan_all_events(self):
        """Scan all event sources"""
        print("[*] Scanning all event sources...")
        
        all_events = {}
        
        for source_name, source_func in self.event_sources.items():
            print(f"  [▶] Scanning {source_name}...")
            try:
                events = source_func()
                all_events[source_name] = events
                
                for event in events:
                    self.storage.add_event(source_name, event)
                
                print(f"  [✓] {source_name}: {len(events)} events found")
            except Exception as e:
                print(f"  [✗] {source_name} failed: {e}")
        
        return all_events
    
    def generate_event_report(self, all_events):
        """Generate comprehensive event report"""
        
        report = f"""
╔════════════════════════════════════════════════════════════════════════════════╗
║              🚨 BTC EVENT MONITOR - REAL-TIME EVENT REPORT 🚨                 ║
║                         {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}
╚════════════════════════════════════════════════════════════════════════════════╝

📊 EVENT SUMMARY
{'─' * 80}

"""
        
        for source_name, events in all_events.items():
            count = len(events)
            icon = "🔴" if count > 5 else "🟡" if count > 2 else "🟢"
            report += f"{icon} {source_name.upper():20} │ {count:3} events\n"
        
        report += f"\n{'─' * 80}\n"
        
        # Twitter/Social Events
        if "twitter" in all_events and all_events["twitter"]:
            report += f"\n🐦 TWITTER/SOCIAL EVENTS ({len(all_events['twitter'])})\n"
            report += "─" * 80\n"
            for event in all_events["twitter"][:3]:
                report += f"  • {event.get('text', event.get('title', ''))[:60]}...\n"
                report += f"    └─ 👍 {event.get('likes', event.get('score', 0))} | 🔄 {event.get('retweets', event.get('comments', 0))}\n"
        
        # Price Movement Events
        if "price_movements" in all_events and all_events["price_movements"]:
            report += f"\n📈 PRICE MOVEMENT EVENTS ({len(all_events['price_movements'])})\n"
            report += "─" * 80\n"
            for event in all_events["price_movements"]:
                direction = "📈" if event.get('direction') == 'UP' else "📉"
                mag = event.get('magnitude', 0)
                report += f"  {direction} {mag:+.2f}% ({event.get('timeframe')})\n"
                report += f"    └─ Severity: {event.get('severity')}\n"
        
        # Volume Spikes
        if "volume_spikes" in all_events and all_events["volume_spikes"]:
            report += f"\n💥 VOLUME SPIKES ({len(all_events['volume_spikes'])})\n"
            report += "─" * 80\n"
            for event in all_events["volume_spikes"]:
                report += f"  • Volume: ${event.get('volume', 0):,.0f}\n"
                report += f"    └─ Ratio: {event.get('ratio', 0)} | Severity: {event.get('severity')}\n"
        
        # Sentiment Shifts
        if "sentiment_shifts" in all_events and all_events["sentiment_shifts"]:
            report += f"\n😱 SENTIMENT SHIFTS ({len(all_events['sentiment_shifts'])})\n"
            report += "─" * 80\n"
            for event in all_events["sentiment_shifts"]:
                report += f"  • {event.get('direction')}: {event.get('change', 0):+.0f} points\n"
                report += f"    └─ Current: {event.get('current', 0)}/100 ({event.get('label')})\n"
        
        # News Events
        if "news" in all_events and all_events["news"]:
            report += f"\n📰 NEWS EVENTS ({len(all_events['news'])})\n"
            report += "─" * 80\n"
            for event in all_events["news"][:3]:
                report += f"  • {event.get('title', '')[:70]}...\n"
                report += f"    └─ Source: {event.get('source', 'Unknown')}\n"
        
        # Event Anomalies
        anomalies = []
        for source_name in all_events.keys():
            anomalies.extend(self.analyzer.detect_anomalies(source_name))
        
        if anomalies:
            report += f"\n⚠️  ANOMALIES DETECTED ({len(anomalies)})\n"
            report += "─" * 80\n"
            for anomaly in anomalies:
                report += f"  • {anomaly.get('type').upper()}: {anomaly.get('event_category')}\n"
                report += f"    └─ {anomaly.get('multiplier', 0)}x normal activity rate\n"
        
        report += f"\n{'═' * 80}\n"
        report += f"Report Time: {datetime.utcnow().isoformat()} UTC\n"
        report += f"Next scan in 5 minutes...\n"
        
        return report
    
    def send_alert(self, message, token_file="/home/ubuntu/.tg_token", chat_id="6471807619"):
        """Send alert to Telegram"""
        try:
            token = open(token_file).read().strip()
        except:
            print("[!] Telegram token not found, skipping send")
            return
        
        # Split into chunks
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

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run real-time event monitoring"""
    print("[*] BTC Event Monitor Starting...\n")
    
    monitor = BtcEventMonitor()
    
    print("[*] Scanning event sources...")
    all_events = monitor.scan_all_events()
    
    print("\n[*] Generating event report...")
    report = monitor.generate_event_report(all_events)
    print(report)
    
    print("[*] Sending to Telegram...")
    monitor.send_alert(report)
    print("[✓] Event scan complete!\n")

if __name__ == "__main__":
    main()
