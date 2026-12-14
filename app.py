"""Flask portfolio tracker – cleaned up and mobile-friendly."""
from flask import Flask, render_template, request
import yfinance as yf

app = Flask(__name__)

# --- Portfolio ---------------------------------------------------------------
portfolio = [
    {'ticker': 'IWM',      'pocet': 36.520244,     'priemerna_cena': 211.06,   'mena': 'USD'},
    {'ticker': 'XLP',      'pocet': 27.725602,     'priemerna_cena': 75.32,    'mena': 'USD'},
    {'ticker': 'XLK',      'pocet': 3.471333,      'priemerna_cena': 149.13,    'mena': 'USD'},
    {'ticker': 'IVV',      'pocet': 83.796871,     'priemerna_cena': 621.84,   'mena': 'USD'},
    {'ticker': 'IEMG',     'pocet': 120.651603,    'priemerna_cena': 55.79,    'mena': 'USD'},
    {'ticker': 'CNDX.L',   'pocet': 3.680815,      'priemerna_cena': 1278.72,  'mena': 'USD'},
    {'ticker': 'DTLA.L',   'pocet': 8275.63052713, 'priemerna_cena': 4.4404,   'mena': 'USD'},
    {'ticker': 'DTLA.L',   'pocet': 192.0405,      'priemerna_cena': 4.7417,   'mena': 'USD'},
    {'ticker': 'VWCE.DE',  'pocet': 145.38962679,  'priemerna_cena': 113.16,   'mena': 'EUR'},
    {'ticker': 'BRYN.DE',  'pocet': 13.72,         'priemerna_cena': 404.95,   'mena': 'EUR'},
    {'ticker': 'ABEA.DE',  'pocet': 1.9812,        'priemerna_cena': 261.73,   'mena': 'EUR'},
    {'ticker': 'VWCE.DE',  'pocet': 78.8349,       'priemerna_cena': 152.71,   'mena': 'EUR'},
    {'ticker': 'IS04.DE',  'pocet': 6024.174,      'priemerna_cena': 2.7691,   'mena': 'EUR'},
    {'ticker': 'SEMI.AS',  'pocet': 115.000,       'priemerna_cena': 14.929,   'mena': 'EUR'},
    {'ticker': 'SXRV.DE',  'pocet': 8.3967,        'priemerna_cena': 1369.27,  'mena': 'EUR'},
    {'ticker': 'VGLA.DE',  'pocet': 252.85855901,  'priemerna_cena': 4.3742,   'mena': 'EUR'}, 
    {'ticker': 'VGLA.DE',  'pocet': 521.2565,      'priemerna_cena': 4.2544,   'mena': 'EUR'},
    {'ticker': 'MDO.DE',   'pocet': 2.3189563,     'priemerna_cena': 228.4,    'mena': 'EUR'},
    {'ticker': 'TTD',      'pocet': 8.78143409,    'priemerna_cena': 22.35,    'mena': 'USD'},
    {'ticker': 'IBKR',     'pocet': 0.8788,        'priemerna_cena': 80.17,    'mena': 'USD'},
    {'ticker': 'SXRV.DE',  'pocet': 4.5041,        'priemerna_cena': 1397.80,  'mena': 'EUR'},
    {'ticker': 'BN',       'pocet': 7.92070238,    'priemerna_cena': 39.93,    'mena': 'USD'},
    {'ticker': 'EGLN.L',   'pocet': 68.951,        'priemerna_cena': 70.7831,  'mena': 'EUR'},
    {'ticker': 'CSU.TO',   'pocet': 0.3048237,     'priemerna_cena': 3025.75,  'mena': 'CAD'},
]

CLOSED_PROFIT_USD = 2635.68
TOTAL_DIVIDENDS_USD = 13596.72


def get_fx_rate(pair: str, fallback: float = 1.0) -> float:
    """Fetch an FX rate from Yahoo Finance, returning a fallback on failure."""
    try:
        rate = yf.Ticker(pair).info.get('regularMarketPrice')
        if rate:
            return float(rate)
    except Exception as e:
        print(f"FX fetch failed for {pair}: {e}")
    return fallback


def get_price(ticker: str, cache: dict):
    """Return current price for a ticker, using an in-memory cache."""
    if ticker in cache:
        return cache[ticker]
    info = yf.Ticker(ticker).info
    price = info.get('currentPrice') or info.get('regularMarketPrice')
    if price is None:
        raise ValueError("Price unavailable")
    cache[ticker] = price
    return price


@app.route('/')
def index():
    # Načítanie parametra triedenia podľa odkazu v HTML (?sort=...)
    sort_by = request.args.get('sort', 'ticker')

    eur_usd = get_fx_rate('EURUSD=X')
    cad_usd = get_fx_rate('CADUSD=X')
    usd_eur = 1 / eur_usd if eur_usd else 1.0

    price_cache: dict = {}
    rows = []
    total_value_usd = 0.0
    total_pl_usd = 0.0

    for i, pos in enumerate(portfolio, start=1):
        ticker = pos['ticker']
        try:
            price = get_price(ticker, price_cache)
            fx = {'USD': 1.0, 'EUR': eur_usd, 'CAD': cad_usd}[pos['mena']]

            avg_usd = pos['priemerna_cena'] * fx
            cur_usd = price * fx
            value_usd = cur_usd * pos['pocet']
            pl_usd = value_usd - (avg_usd * pos['pocet'])

            total_value_usd += value_usd
            total_pl_usd += pl_usd

            # Prepočty hodnôt pozície do EUR pre HTML zobrazenie
            value_eur = value_usd * usd_eur
            pl_eur = pl_usd * usd_eur
            
            # Výpočet percentuálneho zisku/straty pozície
            total_cost_usd = avg_usd * pos['pocet']
            pl_pct = (pl_usd / total_cost_usd * 100) if total_cost_usd else 0.0

        except Exception as e:
            print(f"Data error for {ticker}: {e}")
            price = value_eur = pl_eur = pl_pct = 0.0

        # Kľúče v slovníku sú pomenované presne podľa atribútov v HTML (p.ticker, p.value_eur...)
        rows.append({
            'index': i,
            'ticker': ticker,
            'mena': pos['mena'],
            'pocet': pos['pocet'],
            'priemerna_cena': pos['priemerna_cena'],
            'current_price': price,
            'value_eur': value_eur,
            'pl_eur': pl_eur,
            'pl_pct': pl_pct,
        })

    # Pomocná funkcia na bezpečné ošetrenie prípadných nečíselných hodnôt pri triedení
    def num(v):
        return v if isinstance(v, (int, float)) else float('-inf')

    # Logika triedenia napasovaná na navigačné menu z HTML
    if sort_by == 'ticker':
        rows.sort(key=lambda x: x['ticker'])
    elif sort_by == 'value':
        rows.sort(key=lambda x: num(x['value_eur']), reverse=True)
    elif sort_by == 'pl':
        rows.sort(key=lambda x: num(x['pl_eur']), reverse=True)
    elif sort_by == 'pl_pct':
        rows.sort(key=lambda x: num(x['pl_pct']), reverse=True)

    # Odosielanie premenných pomenovaných presne podľa Jinja2 tagov v šablóne
    return render_template(
        'portfolio_live.html',
        positions=rows,
        total_value_usd=total_value_usd,
        total_value_eur=total_value_usd * usd_eur,
        total_pl_usd=total_pl_usd,
        total_pl_eur=total_pl_usd * usd_eur,
        closed_profit_usd=CLOSED_PROFIT_USD,
        closed_profit_eur=CLOSED_PROFIT_USD * usd_eur,
        total_dividends_usd=TOTAL_DIVIDENDS_USD,
        total_dividends_eur=TOTAL_DIVIDENDS_USD * usd_eur,
        eur_usd_rate=eur_usd,
        cad_usd_rate=cad_usd,
        sort_by=sort_by,
    )


if __name__ == '__main__':
    app.run(debug=True)
