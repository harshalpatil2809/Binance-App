"""Command-line interface for trading bot."""

import argparse
import sys
import logging
from typing import Optional

from bot.logging_config import setup_logging, get_logger
from bot.client import BinanceClient, BinanceClientError
from bot.orders import OrderManager
from bot.validators import (
    validate_all_order_params,
    ValidationError
)


def setup_cli_parser() -> argparse.ArgumentParser:
    """
    Setup command-line argument parser.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Trading Bot - Place orders on testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1
  
  # Place a limit sell order
  python cli.py -s ETHUSDT -d SELL -t LIMIT -q 1.0 -p 2000 -l 2
  
  # Set custom logging level
  python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1 --log-level DEBUG
        """
    )
    
    # Required arguments
    parser.add_argument(
        "-s", "--symbol",
        required=True,
        help="Trading symbol (e.g., BTCUSDT, ETHUSDT)"
    )
    
    parser.add_argument(
        "-d", "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side"
    )
    
    parser.add_argument(
        "-t", "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT"],
        help="Order type"
    )
    
    parser.add_argument(
        "-q", "--quantity",
        required=True,
        help="Order quantity"
    )
    
    # Optional arguments
    parser.add_argument(
        "-p", "--price",
        default=None,
        help="Order price (required for LIMIT orders)"
    )
    
    parser.add_argument(
        "-l", "--leverage",
        default="1",
        help="Leverage level (1-125, default: 1)"
    )
    
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (or set BINANCE_API_KEY environment variable)"
    )
    
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (or set BINANCE_API_SECRET environment variable)"
    )
    
    parser.add_argument(
        "--mainnet",
        action="store_true",
        help="Use mainnet instead of testnet (default: testnet)"
    )
    
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level (default: INFO)"
    )
    
    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Log file directory (default: logs)"
    )
    
    return parser


def main(args: Optional[list] = None) -> int:
    """
    Main entry point for CLI.
    
    Args:
        args: Command-line arguments (for testing)
    
    Returns:
        Exit code
    """
    # Parse arguments
    parser = setup_cli_parser()
    parsed_args = parser.parse_args(args)
    
    # Setup logging
    log_level = getattr(logging, parsed_args.log_level)
    logger = setup_logging(log_dir=parsed_args.log_dir, log_level=log_level)
    
    logger.info("=" * 60)
    logger.info("Trading Bot Started")
    logger.info("=" * 60)
    
    try:
        # Validate all input parameters
        logger.info("Validating input parameters...")
        symbol, side, order_type, quantity, price, leverage = validate_all_order_params(
            symbol=parsed_args.symbol,
            side=parsed_args.side,
            order_type=parsed_args.order_type,
            quantity=parsed_args.quantity,
            price=parsed_args.price,
            leverage=parsed_args.leverage
        )
        logger.info("✓ All input parameters validated successfully")
        
        # Initialize Binance client
        logger.info("Connecting to Binance Futures API...")
        client = BinanceClient(
            api_key=parsed_args.api_key,
            api_secret=parsed_args.api_secret,
            testnet=not parsed_args.mainnet
        )
        logger.info(f"✓ Connected to {'testnet' if not parsed_args.mainnet else 'mainnet'}")
        
        # Create order manager
        order_manager = OrderManager(client)
        
        # Create and place order
        logger.info("Creating order...")
        order = order_manager.create_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price if order_type == "LIMIT" else None,
            leverage=leverage
        )
        
        logger.info("Placing order on Binance Futures Testnet...")
        api_response = order_manager.place_order(order)
        
        # Print formatted output
        output = order_manager.format_order_output(order, api_response)
        print("\n" + output + "\n")
        logger.info(output)
        
        # Print account info
        try:
            logger.info("Fetching account information...")
            account_info = client.get_account_info()
            balance = account_info.get("totalWalletBalance", "N/A")
            print(f"Account Balance: {balance} USDT\n")
            logger.info(f"Account Balance: {balance} USDT")
        except Exception as e:
            logger.warning(f"Could not fetch account info: {str(e)}")
        
        client.close()
        logger.info("=" * 60)
        logger.info("Trading Bot Completed Successfully")
        logger.info("=" * 60)
        
        return 0
    
    except ValidationError as e:
        error_msg = f"Validation Error: {str(e)}"
        logger.error(error_msg)
        print(f"\n❌ {error_msg}\n")
        return 1
    
    except BinanceClientError as e:
        error_msg = f"Binance API Error: {str(e)}"
        logger.error(error_msg)
        print(f"\n❌ {error_msg}\n")
        return 1
    
    except Exception as e:
        error_msg = f"Unexpected Error: {str(e)}"
        logger.error(error_msg, exc_info=True)
        print(f"\n❌ {error_msg}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
