# Binance Futures Trading Bot

A clean, production-ready Python trading bot for placing orders on **Binance Futures Testnet (USDT-M)**.

## Features

✅ **Core Functionality**
- Place **Market** and **Limit** orders
- Support for **BUY** and **SELL** sides
- Adjustable leverage (1-125x)
- Clean CLI interface with argument validation
- Comprehensive error handling and logging

✅ **Code Quality**
- Modular, reusable architecture
- Type hints throughout
- Input validation on all parameters
- Separation of concerns (client, orders, validators, logging)

✅ **Logging & Monitoring**
- Detailed logs with timestamps
- Separate error logs
- Console and file output
- DEBUG, INFO, WARNING, ERROR levels

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance API client wrapper
│   ├── orders.py            # Order management logic
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging configuration
├── cli.py                   # CLI entry point (argparse)
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── logs/                    # Log files directory
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Binance Futures Testnet account (free registration)
- API credentials from testnet

### 2. Get Binance Testnet Credentials

1. Go to: https://testnet.binancefuture.com
2. Register a new account
3. Navigate to **API Management**
4. Create new API key and secret
5. Copy your API credentials

### 3. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 4. Set Environment Variables

**On Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_api_secret_here"
```

**On Windows (Command Prompt):**
```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_api_secret_here
```

**On Linux/macOS:**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

Or pass them directly in the command:
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 --api-key "your_key" --api-secret "your_secret"
```

## Usage Examples

### 1. Place a Market Buy Order

```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1
```

### 2. Place a Limit Sell Order

```bash
python cli.py -s ETHUSDT -d SELL -t LIMIT -q 1.0 -p 2000.0
```

### 3. Place an Order with Custom Leverage

```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.5 -l 5
```

### 4. Set Custom Logging Level (DEBUG for detailed output)

```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 --log-level DEBUG
```

### 5. Use Mainnet (not recommended for testing)

```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 --mainnet
```

### 6. Specify Custom Log Directory

```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 --log-dir ./my_logs
```

## CLI Arguments Reference

| Argument | Short | Type | Required | Description |
|----------|-------|------|----------|-------------|
| symbol | -s | string | ✅ | Trading symbol (e.g., BTCUSDT, ETHUSDT) |
| side | -d | {BUY, SELL} | ✅ | Order side |
| type | -t | {MARKET, LIMIT} | ✅ | Order type |
| quantity | -q | float | ✅ | Order quantity |
| price | -p | float | ❌ | Price (required for LIMIT orders) |
| leverage | -l | int | ❌ | Leverage 1-125 (default: 1) |
| api-key | - | string | ❌ | Binance API key |
| api-secret | - | string | ❌ | Binance API secret |
| --mainnet | - | flag | ❌ | Use mainnet (default: testnet) |
| --log-level | - | {DEBUG, INFO, WARNING, ERROR} | ❌ | Logging level (default: INFO) |
| --log-dir | - | string | ❌ | Log directory (default: logs) |

## Example Output

```
============================================================
ORDER PLACED SUCCESSFULLY
============================================================
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Quantity:      0.1
Leverage:      1x
Order ID:      123456789
Status:        FILLED
Timestamp:     2024-01-15T10:30:45.123456
============================================================

Account Balance: 1000.00 USDT
```

## Module Documentation

### BinanceClient (`bot/client.py`)

Wrapper around Binance Futures API.

**Key Methods:**
- `place_order(symbol, side, order_type, quantity, price, leverage)` - Place an order
- `get_account_info()` - Get account balance and info
- `get_order_status(symbol, order_id)` - Check order status
- `cancel_order(symbol, order_id)` - Cancel an order
- `get_exchange_info()` - Get exchange trading rules

### OrderManager (`bot/orders.py`)

High-level order management interface.

**Key Methods:**
- `create_order(...)` - Create an Order object
- `place_order(order)` - Place the order via API
- `place_market_order(...)` - Convenience for market orders
- `place_limit_order(...)` - Convenience for limit orders
- `get_order_status(symbol, order_id)` - Check order status
- `cancel_order(symbol, order_id)` - Cancel an order

### Input Validators (`bot/validators.py`)

Comprehensive input validation.

**Functions:**
- `validate_symbol(symbol)` - Validate trading symbol
- `validate_side(side)` - Validate BUY/SELL
- `validate_order_type(order_type)` - Validate MARKET/LIMIT
- `validate_quantity(quantity)` - Validate quantity
- `validate_price(price)` - Validate price
- `validate_leverage(leverage)` - Validate leverage (1-125)
- `validate_all_order_params(...)` - Validate all parameters together

### Logging (`bot/logging_config.py`)

Structured logging with file and console output.

**Features:**
- Detailed logs file (`logs/trading_bot_YYYYMMDD_HHMMSS.log`)
- Error logs file (`logs/trading_bot_errors_YYYYMMDD_HHMMSS.log`)
- Console output with appropriate level
- Timestamps and line numbers in file logs

## Error Handling

The bot handles common errors gracefully:

1. **ValidationError** - Invalid input parameters
   - Missing required fields
   - Invalid values (price <= 0, leverage > 125, etc.)

2. **BinanceClientError** - API communication issues
   - Missing/invalid API credentials
   - Invalid symbols
   - Network errors
   - API rate limits

3. **General Exceptions** - Unexpected errors
   - All exceptions logged with stack traces
   - Exit code 1 on error, 0 on success

## Log Files

Logs are stored in the `logs/` directory with timestamps:

```
logs/
├── trading_bot_20240115_103045.log        # All activity
└── trading_bot_errors_20240115_103045.log # Errors only
```

**Log Levels:**
- **DEBUG** - Detailed execution info
- **INFO** - General informational messages
- **WARNING** - Warning messages
- **ERROR** - Error messages and exceptions

## Testing the Bot

### Step 1: Verify Installation
```bash
python cli.py --help
```

### Step 2: Test with MARKET order
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.001 --log-level DEBUG
```

### Step 3: Test with LIMIT order
```bash
python cli.py -s ETHUSDT -d SELL -t LIMIT -q 0.01 -p 2000
```

### Step 4: Check Binance Testnet
1. Login to https://testnet.binancefuture.com
2. Go to **Futures Orders** to see your placed orders
3. Verify order details match your command

## Advanced Features

### Use as Python Library

```python
from bot.client import BinanceClient
from bot.orders import OrderManager
from bot.logging_config import setup_logging

# Setup logging
setup_logging()

# Create client and manager
client = BinanceClient(
    api_key="your_key",
    api_secret="your_secret",
    testnet=True
)
manager = OrderManager(client)

# Place order programmatically
response = manager.place_market_order(
    symbol="BTCUSDT",
    side="BUY",
    quantity=0.1,
    leverage=1
)

print(f"Order ID: {response['orderId']}")
client.close()
```

## Troubleshooting

### Issue: "API credentials not provided"
**Solution:** Set environment variables or pass `--api-key` and `--api-secret` to CLI

### Issue: "Invalid symbol"
**Solution:** Ensure symbol ends with "USDT" (e.g., BTCUSDT not BTC)

### Issue: "Price is required for LIMIT orders"
**Solution:** Use `-p` or `--price` flag for LIMIT orders

### Issue: "Quantity must be greater than 0"
**Solution:** Use positive quantity values

### Issue: Can't connect to API
**Solution:** 
- Check internet connection
- Verify API credentials are correct
- Ensure you're using testnet URL
- Check if Binance API is accessible

## Supported Symbols

USDT Trading Pairs on Binance Futures:
- BTCUSDT, ETHUSDT, BNBUSDT, ADAUSDT, DOGEUSDT, XRPUSDT, LTCUSDT, MATICUSDT, SOLUSDT, LINKUSDT, etc.

Check available symbols: https://testnet.binancefuture.com/en/futures/BTCUSDT

## API Documentation

- **Binance Futures API:** https://binance-docs.github.io/apidocs/futures/en/
- **Testnet Base URL:** https://testnet.binancefuture.com
- **API Docs for Testnet:** https://binance-docs.github.io/apidocs/futures/en/#testnet

## Code Quality

- ✅ Type hints on all functions
- ✅ Comprehensive docstrings
- ✅ Error handling with custom exceptions
- ✅ Separation of concerns (client, orders, validation, logging)
- ✅ Reusable components (can be used as library)
- ✅ Proper logging throughout

## Performance

- Minimal dependencies (requests, python-binance)
- Fast parameter validation
- Efficient API calls
- No unnecessary network requests

## Security Notes

⚠️ **Important:**
- Never hardcode API keys in code
- Use environment variables or command-line arguments
- Rotate API keys regularly
- Always use testnet for testing
- API keys should have IP restrictions set in Binance

## Limitations & Future Enhancements

Current Limitations:
- Single order placement (no batch orders)
- No stop-loss/take-profit (bonus feature)
- No order history persistence

Possible Enhancements:
- OCO (One-Cancels-Other) orders
- Stop-Limit orders
- Grid trading
- Order history database
- Web UI
- Real-time order monitoring
- Position management

## Exit Codes

- `0` - Success
- `1` - Validation error or API error

## License

This project is provided as-is for educational and testing purposes.

## Support

For issues or questions:
1. Check the log files in `logs/` directory
2. Review error messages in console output
3. Verify API credentials and network connectivity
4. Check Binance API documentation

---

**Happy Trading! 🚀**

*Remember: This bot operates on Binance Futures Testnet. Start with small quantities for testing.*
