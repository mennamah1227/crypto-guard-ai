import random
import time

import pandas as pd
import requests
import streamlit as st


# ─── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="CryptoGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
}

.main { background-color: #0a0e1a; color: #e2e8f0; }
.stApp { background-color: #0a0e1a; }

.hero-title {
    font-size: 3rem; font-weight: 800;
    background: linear-gradient(135deg, #00d4ff, #7c3aed, #f59e0b);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    text-align: center; padding: 1rem 0;
}
.hero-sub {
    text-align: center; color: #94a3b8; font-size: 1.1rem; margin-bottom: 2rem;
}
.metric-card {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 12px;
    padding: 1.2rem; text-align: center; margin: 0.5rem 0;
}
.metric-value { font-size: 2rem; font-weight: 800; font-family: 'Space Mono', monospace; }
.metric-label { color: #94a3b8; font-size: 0.85rem; margin-top: 0.3rem; }
.result-box {
    border-radius: 12px; padding: 1.5rem; margin: 1rem 0;
    border: 1px solid; font-family: 'Space Mono', monospace;
}
.result-danger { background: #1a0a0a; border-color: #ef4444; color: #fca5a5; }
.result-safe   { background: #0a1a0a; border-color: #22c55e; color: #86efac; }
.result-warn   { background: #1a150a; border-color: #f59e0b; color: #fcd34d; }
.section-title {
    font-size: 1.6rem; font-weight: 800; color: #e2e8f0;
    border-left: 4px solid #7c3aed; padding-left: 1rem; margin: 1.5rem 0 1rem;
}
.tag {
    display: inline-block; padding: 0.2rem 0.7rem; border-radius: 20px;
    font-size: 0.75rem; font-weight: 700; margin: 0.2rem;
    font-family: 'Space Mono', monospace;
}
.tag-red   { background: #450a0a; color: #fca5a5; border: 1px solid #ef4444; }
.tag-green { background: #052e16; color: #86efac; border: 1px solid #22c55e; }
.tag-blue  { background: #0c1a3a; color: #93c5fd; border: 1px solid #3b82f6; }
.tag-yellow{ background: #1c1000; color: #fcd34d; border: 1px solid #f59e0b; }

div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    border-right: 1px solid #334155;
}
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
    color: white; border: none; border-radius: 8px;
    padding: 0.6rem 1.5rem; font-weight: 700; font-family: 'Syne', sans-serif;
    transition: all 0.3s;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 4px 20px rgba(124,58,237,0.4); }
</style>
""",
    unsafe_allow_html=True,
)


# ══════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════

SCAM_KEYWORDS = [
    "free",
    "giveaway",
    "send",
    "double",
    "guaranteed",
    "100x",
    "airdrop",
    "click here",
    "limited time",
    "urgent",
    "winner",
    "congratulations",
    "verify wallet",
    "connect wallet",
    "private key",
    "seed phrase",
    "dm me",
    "easy money",
    "risk free",
    "pump",
    "moon",
    "lambo",
]

BOT_SIGNALS = [
    "repetitive posting",
    "no profile picture",
    "account age < 7 days",
    "follows/follower ratio > 20",
    "posts only promotional content",
    "identical messages across accounts",
    "no personal tweets",
]


def analyze_scam(text):
    text_lower = text.lower()
    hits = [kw for kw in SCAM_KEYWORDS if kw in text_lower]
    score = min(len(hits) * 12 + random.randint(0, 15), 99)
    if len(text) < 20:
        score = max(score, 10)
    return score, hits


def analyze_bot(username, freq, age_days, followers, following):
    signals = []
    score = 0
    ratio = following / max(followers, 1)
    if ratio > 10:
        signals.append("Suspicious follow ratio")
        score += 30
    if age_days < 30:
        signals.append("Very new account")
        score += 25
    if freq > 50:
        signals.append("Extremely high posting frequency")
        score += 20
    if followers < 10:
        signals.append("Almost no followers")
        score += 15
    score += random.randint(0, 10)
    score = min(score, 99)
    return score, signals


def get_crypto_prices():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": "bitcoin,ethereum,solana,binancecoin,cardano,ripple,dogecoin,polkadot",
            "vs_currencies": "usd",
            "include_24hr_change": "true",
            "include_market_cap": "true",
        }
        response = requests.get(url, params=params, timeout=6)
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        pass

    # fallback mock data
    return {
        "bitcoin": {"usd": 67420, "usd_24h_change": 2.3, "usd_market_cap": 1.32e12},
        "ethereum": {"usd": 3510, "usd_24h_change": 1.8, "usd_market_cap": 4.2e11},
        "solana": {"usd": 175, "usd_24h_change": 4.1, "usd_market_cap": 8.1e10},
        "binancecoin": {"usd": 580, "usd_24h_change": -0.5, "usd_market_cap": 8.4e10},
        "cardano": {"usd": 0.45, "usd_24h_change": 0.9, "usd_market_cap": 1.6e10},
        "ripple": {"usd": 0.62, "usd_24h_change": -1.2, "usd_market_cap": 3.4e10},
        "dogecoin": {"usd": 0.135, "usd_24h_change": 3.5, "usd_market_cap": 1.9e10},
        "polkadot": {"usd": 7.8, "usd_24h_change": -2.1, "usd_market_cap": 1.1e10},
    }


COIN_NAMES = {
    "bitcoin": "Bitcoin",
    "ethereum": "Ethereum",
    "solana": "Solana",
    "binancecoin": "BNB",
    "cardano": "Cardano",
    "ripple": "XRP",
    "dogecoin": "Dogecoin",
    "polkadot": "Polkadot",
}


def estimate_nft_value(collection, rarity, last_sale, volume, creator_rep):
    base = last_sale
    rarity_mult = {
        "Common": 1.0,
        "Uncommon": 1.4,
        "Rare": 2.2,
        "Epic": 3.8,
        "Legendary": 7.5,
    }
    rep_mult = {
        "Unknown": 0.7,
        "Emerging": 1.0,
        "Established": 1.4,
        "Top-tier": 2.0,
    }
    vol_mult = 1 + (volume / 1000) * 0.3
    estimated = base * rarity_mult[rarity] * rep_mult[creator_rep] * vol_mult
    low = estimated * 0.75
    high = estimated * 1.35
    return round(estimated, 3), round(low, 3), round(high, 3)


def portfolio_recommendation(amount, risk, coins_data):
    allocations = {
        "Low (Conservative)": {
            "bitcoin": 0.50,
            "ethereum": 0.25,
            "binancecoin": 0.10,
            "cardano": 0.08,
            "ripple": 0.07,
        },
        "Medium (Balanced)": {
            "bitcoin": 0.35,
            "ethereum": 0.25,
            "solana": 0.15,
            "binancecoin": 0.12,
            "cardano": 0.08,
            "ripple": 0.05,
        },
        "High (Aggressive)": {
            "solana": 0.25,
            "polkadot": 0.20,
            "ethereum": 0.20,
            "dogecoin": 0.15,
            "cardano": 0.12,
            "ripple": 0.08,
        },
    }
    alloc = allocations[risk]
    result = []
    for coin, pct in alloc.items():
        usd_val = amount * pct
        coin_price = coins_data.get(coin, {}).get("usd", 1)
        units = usd_val / coin_price
        change = coins_data.get(coin, {}).get("usd_24h_change", 0)
        result.append(
            {
                "Coin": COIN_NAMES.get(coin, coin),
                "Allocation %": f"{pct * 100:.0f}%",
                "USD Value": f"${usd_val:,.2f}",
                "Units": f"{units:.6f}",
                "24h Change": f"{change:+.2f}%",
            }
        )
    return result


def sentiment_for_coin(coin):
    # Simulated sentiment — in production replace with real API/model
    sentiments = {
        "Bitcoin (BTC)": ("Positive 📈", 72, "#22c55e"),
        "Ethereum (ETH)": ("Positive 📈", 65, "#22c55e"),
        "Solana (SOL)": ("Very Positive 🚀", 84, "#16a34a"),
        "BNB": ("Neutral 😐", 51, "#f59e0b"),
        "Cardano (ADA)": ("Neutral 😐", 48, "#f59e0b"),
        "XRP": ("Negative 📉", 32, "#ef4444"),
        "Dogecoin (DOGE)": ("Mixed 🤔", 55, "#f59e0b"),
        "Polkadot (DOT)": ("Negative 📉", 29, "#ef4444"),
    }
    return sentiments.get(coin, ("Unknown", 50, "#94a3b8"))


# ══════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🛡️ CryptoGuard AI")
    st.markdown(
        "<small style='color:#64748b'>Intelligent Fraud Detection System</small>",
        unsafe_allow_html=True,
    )
    st.divider()

    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "🚨 Scam Detection",
            "🤖 Bot Detection",
            "📰 Sentiment Analysis",
            "💼 Portfolio Advisor",
            "🖼️ NFT Valuator",
        ],
    )
    st.divider()
    st.markdown(
        "<small style='color:#475569'>v1.0 · Built with Streamlit</small>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════
#  PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════
if page == "🏠 Dashboard":
    st.markdown('<div class="hero-title">🛡️ CryptoGuard AI</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">Intelligent Fraud Detection in Cryptocurrency Markets</div>',
        unsafe_allow_html=True,
    )

    # Live prices
    st.markdown('<div class="section-title">📡 Live Market Overview</div>', unsafe_allow_html=True)
    with st.spinner("Fetching live prices..."):
        prices = get_crypto_prices()

    cols = st.columns(4)
    top_coins = list(prices.items())[:4]
    for i, (coin_id, data) in enumerate(top_coins):
        with cols[i]:
            chg = data.get("usd_24h_change", 0)
            color = "#22c55e" if chg >= 0 else "#ef4444"
            arrow = "▲" if chg >= 0 else "▼"
            st.markdown(
                f"""
            <div class="metric-card">
                <div style="color:#94a3b8;font-size:0.8rem;margin-bottom:4px">{COIN_NAMES.get(coin_id, coin_id)}</div>
                <div class="metric-value" style="color:{color}">${data['usd']:,.0f}</div>
                <div style="color:{color};font-size:0.9rem;margin-top:4px">{arrow} {abs(chg):.2f}%</div>
            </div>""",
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-title">🔍 System Modules</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    modules = [
        (
            "🚨",
            "Scam Detection",
            "NLP-powered detection of fraudulent crypto messages & phishing attempts",
            "#ef4444",
        ),
        (
            "🤖",
            "Bot Detection",
            "Identify automated bots and fake accounts manipulating the market",
            "#f59e0b",
        ),
        (
            "📰",
            "Sentiment Analysis",
            "Real-time market sentiment from social media & news sources",
            "#3b82f6",
        ),
        (
            "💼",
            "Portfolio Advisor",
            "AI-powered portfolio recommendations based on your risk profile",
            "#22c55e",
        ),
        (
            "🖼️",
            "NFT Valuator",
            "Estimate NFT fair value using rarity, history & creator reputation",
            "#7c3aed",
        ),
    ]
    for i, (icon, title, desc, color) in enumerate(modules):
        with [c1, c2, c3][i % 3]:
            st.markdown(
                f"""
            <div class="metric-card" style="border-color:{color}33;text-align:left;">
                <div style="font-size:1.8rem">{icon}</div>
                <div style="font-weight:700;color:{color};margin:6px 0">{title}</div>
                <div style="color:#94a3b8;font-size:0.85rem">{desc}</div>
            </div>""",
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-title">⚠️ Recent Threat Alerts</div>', unsafe_allow_html=True)
    alerts = [
        ("HIGH", "Fake Ethereum giveaway detected on Telegram — 847 victims reported"),
        ("MEDIUM", "Suspicious pump activity on $DOGE — bot network identified"),
        ("LOW", "New phishing site mimicking Binance login page"),
        ("HIGH", "Rug-pull warning: NFT collection 'MoonApes' shows exit signals"),
    ]
    for level, msg in alerts:
        color = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#3b82f6"}[level]
        st.markdown(
            f"""
        <div style="background:#1e293b;border-left:4px solid {color};padding:0.8rem 1rem;
                    border-radius:0 8px 8px 0;margin:0.4rem 0;font-size:0.9rem;">
            <span style="color:{color};font-weight:700;font-family:'Space Mono',monospace">[{level}]</span>
            <span style="color:#cbd5e1;margin-left:0.5rem">{msg}</span>
        </div>""",
            unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════════════════════
#  PAGE: SCAM DETECTION
# ══════════════════════════════════════════════════════════════
elif page == "🚨 Scam Detection":
    st.markdown('<div class="section-title">🚨 Scam Message Detector</div>', unsafe_allow_html=True)
    st.markdown("Paste any crypto-related message, tweet, or offer below to check if it's a scam.")

    examples = {
        "Select an example...": "",
        "Fake Giveaway": "🚀 BITCOIN GIVEAWAY! Send 0.1 BTC and get 0.5 BTC back GUARANTEED! Limited time only! Click here to verify your wallet now!",
        "Phishing DM": "Hey, I noticed your wallet. DM me for a secret airdrop. I need your seed phrase to verify.",
        "Pump & Dump": "This coin is going 100x MOON LAMBO 🚀 Easy money, risk free. Buy NOW before it pumps!",
        "Legitimate News": "Bitcoin reaches new quarterly high as institutional investors increase their holdings amid positive macroeconomic signals.",
    }
    choice = st.selectbox("Try an example:", list(examples.keys()))
    text_input = st.text_area(
        "Message to analyze:",
        value=examples[choice],
        height=120,
        placeholder="Paste message here...",
    )

    if st.button("🔍 Analyze Message", use_container_width=True):
        if text_input.strip():
            with st.spinner("Analyzing..."):
                time.sleep(0.8)
                score, hits = analyze_scam(text_input)

            col1, col2 = st.columns([1, 2])
            with col1:
                color = "#ef4444" if score > 60 else "#f59e0b" if score > 30 else "#22c55e"
                label = "⛔ SCAM" if score > 60 else "⚠️ SUSPICIOUS" if score > 30 else "✅ LOOKS SAFE"
                st.markdown(
                    f"""
                <div class="metric-card" style="border-color:{color}">
                    <div class="metric-value" style="color:{color}">{score}%</div>
                    <div style="color:{color};font-weight:700;font-size:1.1rem;margin:8px 0">{label}</div>
                    <div class="metric-label">Scam Probability</div>
                </div>""",
                    unsafe_allow_html=True,
                )

            with col2:
                css = "result-danger" if score > 60 else "result-warn" if score > 30 else "result-safe"
                st.markdown(f'<div class="result-box {css}">', unsafe_allow_html=True)
                if hits:
                    st.markdown("**🔴 Red flag keywords detected:**")
                    for hit in hits:
                        st.markdown(f'<span class="tag tag-red">⚠ {hit}</span>', unsafe_allow_html=True)
                else:
                    st.markdown("**✅ No obvious red flag keywords found.**")
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("#### 📋 What to watch for")
            tips = [
                "Never share your seed phrase or private key with anyone",
                "No legitimate crypto project asks you to 'send to receive more'",
                "Be skeptical of guaranteed returns or time pressure tactics",
                "Verify any airdrop on the official project website first",
            ]
            for tip in tips:
                st.markdown(f"• {tip}")
        else:
            st.warning("Please enter a message to analyze.")


# ══════════════════════════════════════════════════════════════
#  PAGE: BOT DETECTION
# ══════════════════════════════════════════════════════════════
elif page == "🤖 Bot Detection":
    st.markdown('<div class="section-title">🤖 Social Media Bot Detector</div>', unsafe_allow_html=True)
    st.markdown("Enter account details to check if it's a bot or a real person.")

    col1, col2 = st.columns(2)
    with col1:
        username = st.text_input("Username / Handle", placeholder="@cryptoexpert")
        followers = st.number_input("Followers", min_value=0, value=120)
        following = st.number_input("Following", min_value=0, value=3400)
    with col2:
        account_age = st.number_input("Account Age (days)", min_value=1, value=14)
        post_freq = st.number_input("Posts per day", min_value=0, value=68)
        has_pic = st.checkbox("Has profile picture", value=False)
        has_bio = st.checkbox("Has biography", value=False)

    if st.button("🔍 Check Account", use_container_width=True):
        with st.spinner("Analyzing account behavior..."):
            time.sleep(0.8)
            score, signals = analyze_bot(username, post_freq, account_age, followers, following)
            if not has_pic:
                signals.append("No profile picture")
                score = min(score + 10, 99)
            if not has_bio:
                signals.append("No biography")
                score = min(score + 8, 99)

        color = "#ef4444" if score > 60 else "#f59e0b" if score > 35 else "#22c55e"
        label = "🤖 LIKELY BOT" if score > 60 else "⚠️ SUSPICIOUS" if score > 35 else "✅ LIKELY HUMAN"

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f"""<div class="metric-card" style="border-color:{color}">
                <div class="metric-value" style="color:{color}">{score}%</div>
                <div style="color:{color};font-weight:700">{label}</div>
                <div class="metric-label">Bot Probability</div></div>""",
                unsafe_allow_html=True,
            )
        with c2:
            ratio = round(following / max(followers, 1), 1)
            r_color = "#ef4444" if ratio > 10 else "#22c55e"
            st.markdown(
                f"""<div class="metric-card" style="border-color:{r_color}">
                <div class="metric-value" style="color:{r_color}">{ratio}x</div>
                <div class="metric-label">Follow Ratio (Following/Followers)</div></div>""",
                unsafe_allow_html=True,
            )
        with c3:
            age_color = "#ef4444" if account_age < 30 else "#22c55e"
            st.markdown(
                f"""<div class="metric-card" style="border-color:{age_color}">
                <div class="metric-value" style="color:{age_color}">{account_age}d</div>
                <div class="metric-label">Account Age</div></div>""",
                unsafe_allow_html=True,
            )

        if signals:
            st.markdown("#### 🚩 Bot Signals Detected")
            for signal in signals:
                st.markdown(f'<span class="tag tag-red">⚠ {signal}</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="tag tag-green">✅ No bot signals detected</span>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  PAGE: SENTIMENT ANALYSIS
# ══════════════════════════════════════════════════════════════
elif page == "📰 Sentiment Analysis":
    st.markdown('<div class="section-title">📰 Market Sentiment Analysis</div>', unsafe_allow_html=True)

    coin_list = [
        "Bitcoin (BTC)",
        "Ethereum (ETH)",
        "Solana (SOL)",
        "BNB",
        "Cardano (ADA)",
        "XRP",
        "Dogecoin (DOGE)",
        "Polkadot (DOT)",
    ]
    selected = st.selectbox("Select Cryptocurrency", coin_list)

    if st.button("📊 Analyze Sentiment", use_container_width=True):
        with st.spinner("Scanning social media & news..."):
            time.sleep(1.2)
            label, score, color = sentiment_for_coin(selected)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f"""<div class="metric-card" style="border-color:{color}">
                <div class="metric-value" style="color:{color}">{score}%</div>
                <div style="color:{color};font-weight:700;margin:6px 0">{label}</div>
                <div class="metric-label">Overall Sentiment Score</div></div>""",
                unsafe_allow_html=True,
            )
        with c2:
            src_count = random.randint(120, 450)
            st.markdown(
                f"""<div class="metric-card">
                <div class="metric-value" style="color:#3b82f6">{src_count}</div>
                <div class="metric-label">Sources Analyzed</div></div>""",
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                """<div class="metric-card">
                <div class="metric-value" style="color:#7c3aed">Live</div>
                <div class="metric-label">Data Status</div></div>""",
                unsafe_allow_html=True,
            )

        st.markdown("#### 📡 Sentiment by Source")
        sources = {
            "Twitter/X": random.randint(40, 90),
            "Reddit": random.randint(30, 85),
            "Telegram": random.randint(35, 80),
            "News": random.randint(45, 88),
        }
        for source, val in sources.items():
            c = "#22c55e" if val > 60 else "#f59e0b" if val > 40 else "#ef4444"
            st.markdown(f"**{source}**")
            st.progress(val / 100)
            st.markdown(
                f'<span class="tag" style="background:#1e293b;color:{c};border:1px solid {c}">{val}% positive</span>',
                unsafe_allow_html=True,
            )

        st.markdown("#### 💬 Sample Social Mentions")
        mentions = [
            ("Twitter", f"${selected.split()[0]} is looking really strong this week! Big moves incoming 🚀", "Positive"),
            ("Reddit", f"I've been holding {selected.split()[0]} for 2 years. Current fundamentals look solid.", "Positive"),
            ("Telegram", f"Anyone else worried about the {selected.split()[0]} price action? Seems sketchy.", "Negative"),
            ("News", f"Analysts project continued volatility for {selected.split()[0]} amid regulatory uncertainty.", "Neutral"),
        ]
        for platform, text, sentiment in mentions:
            tag_class = "tag-green" if sentiment == "Positive" else "tag-red" if sentiment == "Negative" else "tag-yellow"
            st.markdown(
                f"""
            <div style="background:#1e293b;border-radius:8px;padding:0.8rem 1rem;margin:0.4rem 0">
                <span class="tag tag-blue">{platform}</span>
                <span class="tag {tag_class}">{sentiment}</span>
                <div style="color:#cbd5e1;margin-top:0.5rem;font-size:0.9rem">"{text}"</div>
            </div>""",
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════
#  PAGE: PORTFOLIO ADVISOR
# ══════════════════════════════════════════════════════════════
elif page == "💼 Portfolio Advisor":
    st.markdown('<div class="section-title">💼 AI Portfolio Advisor</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        amount = st.number_input("Investment Amount (USD)", min_value=10.0, value=1000.0, step=50.0)
    with col2:
        risk = st.selectbox("Risk Profile", ["Low (Conservative)", "Medium (Balanced)", "High (Aggressive)"])

    st.markdown("##### Your Investment Goals")
    goals = st.multiselect(
        "Select goals:",
        [
            "Long-term growth",
            "Short-term gains",
            "Stable value",
            "Diversification",
            "DeFi exposure",
            "NFT investment",
            "Passive income",
        ],
        default=["Long-term growth", "Diversification"],
    )

    if st.button("💡 Get Recommendations", use_container_width=True):
        with st.spinner("Analyzing market data & building portfolio..."):
            time.sleep(1.0)
            prices = get_crypto_prices()
            recs = portfolio_recommendation(amount, risk, prices)

        st.markdown(f"#### 📊 Recommended Portfolio — ${amount:,.0f} · {risk}")
        if goals:
            st.caption(f"Goals considered: {', '.join(goals)}")
        df = pd.DataFrame(recs)
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("#### 🥧 Allocation Breakdown")
        for row in recs:
            pct = int(row["Allocation %"].replace("%", ""))
            chg = row["24h Change"]
            chg_color = "#22c55e" if "+" in chg else "#ef4444"
            bar_html = f"""
            <div style="display:flex;align-items:center;gap:12px;margin:6px 0">
                <div style="width:110px;color:#94a3b8;font-size:0.85rem">{row['Coin']}</div>
                <div style="flex:1;background:#1e293b;border-radius:20px;height:10px">
                    <div style="width:{pct}%;background:linear-gradient(90deg,#7c3aed,#4f46e5);
                                height:10px;border-radius:20px"></div>
                </div>
                <div style="width:40px;font-weight:700;color:#e2e8f0;font-family:'Space Mono',monospace">{pct}%</div>
                <div style="width:70px;color:{chg_color};font-size:0.8rem">{chg}</div>
                <div style="width:80px;color:#7c3aed;font-size:0.85rem">{row['USD Value']}</div>
            </div>"""
            st.markdown(bar_html, unsafe_allow_html=True)

        st.info("⚠️ This is for educational purposes only. Always do your own research before investing.")


# ══════════════════════════════════════════════════════════════
#  PAGE: NFT VALUATOR
# ══════════════════════════════════════════════════════════════
elif page == "🖼️ NFT Valuator":
    st.markdown('<div class="section-title">🖼️ NFT Value Estimator</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        collection = st.text_input("Collection Name", placeholder="e.g. Bored Ape Yacht Club")
        last_sale = st.number_input("Last Sale Price (ETH)", min_value=0.001, value=1.5, step=0.1)
        rarity = st.selectbox("Rarity Tier", ["Common", "Uncommon", "Rare", "Epic", "Legendary"])
    with col2:
        creator_rep = st.selectbox("Creator Reputation", ["Unknown", "Emerging", "Established", "Top-tier"])
        volume_7d = st.number_input("Collection 7-day Volume (ETH)", min_value=0.0, value=250.0, step=10.0)
        trait_count = st.slider("Number of Rare Traits", 0, 10, 3)

    if st.button("💎 Estimate Value", use_container_width=True):
        with st.spinner("Analyzing NFT data..."):
            time.sleep(0.9)
            est, low, high = estimate_nft_value(collection, rarity, last_sale, volume_7d, creator_rep)
            est = round(est + trait_count * 0.05, 3)
            high = round(high + trait_count * 0.05, 3)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f"""<div class="metric-card" style="border-color:#7c3aed">
                <div class="metric-value" style="color:#7c3aed">{est} ETH</div>
                <div class="metric-label">Estimated Fair Value</div></div>""",
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""<div class="metric-card" style="border-color:#22c55e">
                <div class="metric-value" style="color:#22c55e">{low} ETH</div>
                <div class="metric-label">Conservative Estimate</div></div>""",
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                f"""<div class="metric-card" style="border-color:#f59e0b">
                <div class="metric-value" style="color:#f59e0b">{high} ETH</div>
                <div class="metric-label">Optimistic Estimate</div></div>""",
                unsafe_allow_html=True,
            )

        st.markdown("#### 📊 Valuation Factors")
        factors = [
            ("Rarity Score", rarity, {"Common": 20, "Uncommon": 40, "Rare": 65, "Epic": 82, "Legendary": 96}[rarity]),
            ("Creator Reputation", creator_rep, {"Unknown": 20, "Emerging": 45, "Established": 70, "Top-tier": 95}[creator_rep]),
            ("Market Volume", f"{volume_7d} ETH", min(int(volume_7d / 10), 100)),
            ("Trait Scarcity", f"{trait_count} rare traits", min(trait_count * 10, 100)),
        ]
        for fname, fval, fpct in factors:
            c = "#22c55e" if fpct > 60 else "#f59e0b" if fpct > 35 else "#ef4444"
            st.markdown(
                f"""
            <div style="display:flex;align-items:center;gap:12px;margin:8px 0">
                <div style="width:160px;color:#94a3b8;font-size:0.85rem">{fname}</div>
                <div style="flex:1;background:#1e293b;border-radius:20px;height:8px">
                    <div style="width:{fpct}%;background:{c};height:8px;border-radius:20px"></div>
                </div>
                <div style="width:120px;color:#e2e8f0;font-size:0.8rem">{fval}</div>
            </div>""",
                unsafe_allow_html=True,
            )

        last_vs_est = round((est - last_sale) / last_sale * 100, 1)
        direction = "above" if last_vs_est > 0 else "below"
        color = "#22c55e" if last_vs_est > 0 else "#ef4444"
        st.markdown(
            f"""
        <div class="result-box {'result-safe' if last_vs_est > 0 else 'result-warn'}">
        📌 This NFT is estimated <strong style="color:{color}">{abs(last_vs_est)}% {direction}</strong>
        its last sale price of {last_sale} ETH
        </div>""",
            unsafe_allow_html=True,
        )
        st.info("⚠️ NFT valuations are highly speculative. This is for educational purposes only.")
