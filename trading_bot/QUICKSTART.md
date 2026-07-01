# Quick Start Guide

## 5-Minute Setup

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Binance Testnet Credentials
1. Visit: https://testnet.binancefuture.com
2. Register (free account)
3. API Management → Create API Key
4. Copy your **API Key** and **API Secret**

### 3. Set Environment Variables

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY = "paste_your_key_here"
$env:BINANCE_API_SECRET = "paste_your_secret_here"
```

**Windows (Command Prompt):**
```cmd
set BINANCE_API_KEY=paste_your_key_here
set BINANCE_API_SECRET=paste_your_secret_here
```

**Linux/macOS:**
```bash
export BINANCE_API_KEY="paste_your_key_here"
export BINANCE_API_SECRET="paste_your_secret_here"
```

### 4. Place Your First Order

**Market Buy Order:**
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.001
```

**Success Output:**
```
============================================================
ORDER PLACED SUCCESSFULLY
============================================================
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Quantity:      0.001
Leverage:      1x
Order ID:      1234567890
Status:        FILLED
Timestamp:     2024-01-15T10:30:46.153456
============================================================

Account Balance: 10000.00 USDT
```

## Common Commands

### Market Orders (executed immediately)
```bash
# Buy market
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1

# Sell market
python cli.py -s ETHUSDT -d SELL -t MARKET -q 0.5
```

### Limit Orders (set price)
```bash
# Buy at specific price
python cli.py -s BTCUSDT -d BUY -t LIMIT -q 0.1 -p 43000

# Sell at specific price
python cli.py -s ETHUSDT -d SELL -t LIMIT -q 0.5 -p 2300
```

### With Leverage
```bash
# 5x leverage buy
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 -l 5

# 10x leverage limit sell
python cli.py -s ETHUSDT -d SELL -t LIMIT -q 0.5 -p 2300 -l 10
```

### Debug Mode (see detailed logs)
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 --log-level DEBUG
```

## Supported Trading Pairs

- BTCUSDT (Bitcoin)
- ETHUSDT (Ethereum)
- BNBUSDT (Binance Coin)
- ADAUSDT (Cardano)
- DOGEUSDT (Dogecoin)
- XRPUSDT (Ripple)
- LTCUSDT (Litecoin)
- MATICUSDT (Polygon)
- SOLUSDT (Solana)
- LINKUSDT (Chainlink)

[View all available pairs](https://testnet.binancefuture.com/en/futures/BTCUSDT)

## Verify Orders on Binance

1. Log in to https://testnet.binancefuture.com
2. Go to **Futures Orders**
3. Find your order in the history
4. Compare Order ID from output

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "API credentials not provided" | Set environment variables or use `--api-key` and `--api-secret` |
| "Invalid symbol" | Symbol must end with USDT (e.g., BTCUSDT) |
| "Price is required for LIMIT orders" | Use `-p 1000` to set price |
| Network errors | Check internet connection, wait a moment and retry |
| "Quantity must be greater than 0" | Use positive quantity value |

## Next Steps

- Check [README.md](README.md) for comprehensive documentation
- Review log files in `logs/` directory
- Try different trading pairs
- Explore the code structure in `bot/` directory

## Important Notes

⚠️ This bot operates on **Binance Futures Testnet**
- No real money is involved
- Perfect for testing and learning
- Use small test quantities
- Read [API Documentation](https://binance-docs.github.io/apidocs/futures/en/)

---

**Ready to trade? Run your first order now!** 🚀
