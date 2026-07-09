#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MT5 Python CLI Trading Bot - Multiple Take Profit Support
============================================

Features:
- CLI-based order placement for MetaTrader 5
- Multiple Take Profit (TP) levels with partial position closing
- Single Stop Loss (SL) for all positions
- Config file for credentials (YAML format recommended)
- Hedging mode support (multiple positions per symbol)

Requirements:
    pip install MetaTrader5 pyyaml

Usage:
    python mt5_trader.py --config config.yaml --symbol EURUSD --volume 0.3 --direction buy \
        --entry 1.0850 --sl 1.0800 \
        --tp 1.0900 1.0950 1.1000 1.1050 1.1100 1.1150 1.1200 \
        --tp-volumes 0.05 0.05 0.05 0.05 0.05 0.05 0.05
"""

import argparse
import yaml
import json
import os
import sys
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


@dataclass
class MT5Config:
    """MT5 connection configuration"""
    login: int
    password: str
    server: str
    terminal_path: Optional[str] = None

    @classmethod
    def from_yaml(cls, filepath: str) -> 'MT5Config':
        """Load config from YAML file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        return cls(
            login=int(data['login']),
            password=str(data['password']),
            server=str(data['server']),
            terminal_path=data.get('terminal_path')
        )

    @classmethod
    def from_json(cls, filepath: str) -> 'MT5Config':
        """Load config from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls(
            login=int(data['login']),
            password=str(data['password']),
            server=str(data['server']),
            terminal_path=data.get('terminal_path')
        )

    @classmethod
    def from_env(cls) -> 'MT5Config':
        """Load config from environment variables"""
        return cls(
            login=int(os.environ['MT5_LOGIN']),
            password=os.environ['MT5_PASSWORD'],
            server=os.environ['MT5_SERVER'],
            terminal_path=os.environ.get('MT5_TERMINAL_PATH')
        )


class MT5Trader:
    """MetaTrader 5 Python Trader with Multiple TP Support"""

    def __init__(self, config: MT5Config):
        self.config = config
        self.mt5 = None
        self._initialized = False

    def initialize(self) -> bool:
        """Initialize connection to MT5 terminal"""
        try:
            import MetaTrader5 as mt5
            self.mt5 = mt5
        except ImportError:
            logger.error("MetaTrader5 library not installed. Run: pip install MetaTrader5")
            return False

        init_params = {}
        if self.config.terminal_path:
            init_params['path'] = self.config.terminal_path

        if not self.mt5.initialize(**init_params):
            logger.error(f"MT5 initialize failed: {self.mt5.last_error()}")
            return False

        # Login to account
        authorized = self.mt5.login(
            login=self.config.login,
            password=self.config.password,
            server=self.config.server
        )

        if not authorized:
            logger.error(f"MT5 login failed: {self.mt5.last_error()}")
            self.mt5.shutdown()
            return False

        self._initialized = True
        account_info = self.mt5.account_info()
        logger.info(f"Connected to MT5 | Account: {account_info.login} | Server: {account_info.server}")
        return True

    def shutdown(self):
        """Shutdown MT5 connection"""
        if self._initialized and self.mt5:
            self.mt5.shutdown()
            logger.info("MT5 connection closed")

    def get_symbol_info(self, symbol: str):
        """Get symbol information"""
        info = self.mt5.symbol_info(symbol)
        if info is None:
            # Try to select the symbol
            if not self.mt5.symbol_select(symbol, True):
                logger.error(f"Failed to select symbol: {symbol}")
                return None
            info = self.mt5.symbol_info(symbol)
        return info

    def calculate_lots(self, total_volume: float, tp_volumes: List[float]) -> List[float]:
        """
        Calculate lot sizes for each TP level.
        If tp_volumes not provided, split equally.
        """
        if tp_volumes:
            total_tp = sum(tp_volumes)
            if abs(total_tp - total_volume) > 0.0001:
                logger.warning(f"TP volumes sum ({total_tp}) != total volume ({total_volume}). Adjusting...")
                # Normalize to match total volume
                ratio = total_volume / total_tp
                return [round(v * ratio, 2) for v in tp_volumes]
            return tp_volumes

        # Equal split
        n = len(tp_volumes) if tp_volumes else 1
        lot = round(total_volume / n, 2)
        lots = [lot] * n
        # Adjust last one to match total
        lots[-1] = round(total_volume - sum(lots[:-1]), 2)
        return lots

    def place_market_order(self, symbol: str, volume: float, order_type: int,
                          price: float, sl: float, tp: float, 
                          deviation: int = 20, magic: int = 123456,
                          comment: str = "") -> Optional[Dict]:
        """Place a single market order with SL and TP"""

        request = {
            "action": self.mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": price,
            "deviation": deviation,
            "magic": magic,
            "comment": comment,
            "type_time": self.mt5.ORDER_TIME_GTC,
            "type_filling": self.mt5.ORDER_FILLING_IOC,
        }

        if sl > 0:
            request["sl"] = sl
        if tp > 0:
            request["tp"] = tp

        # Validate order
        check = self.mt5.order_check(request)
        if check is None:
            logger.error(f"Order check failed: {self.mt5.last_error()}")
            return None

        if check.retcode != 0:
            logger.error(f"Order check rejected: {check.retcode} - {check.comment}")
            return None

        # Send order
        result = self.mt5.order_send(request)
        if result is None:
            logger.error(f"Order send failed: {self.mt5.last_error()}")
            return None

        if result.retcode != self.mt5.TRADE_RETCODE_DONE:
            logger.error(f"Order rejected: {result.retcode} - {result.comment}")
            return None

        return {
            "ticket": result.order,
            "volume": volume,
            "price": result.price,
            "sl": sl,
            "tp": tp,
            "retcode": result.retcode
        }

    def place_multiple_tp_order(self, symbol: str, total_volume: float, 
                                direction: str, entry_price: Optional[float],
                                sl: float, tp_levels: List[float],
                                tp_volumes: Optional[List[float]] = None,
                                deviation: int = 20, magic: int = 123456) -> List[Dict]:
        """
        Place multiple orders with different TP levels.

        This is the recommended approach for MT5 since MT5 doesn't natively
        support multiple TPs on a single order.

        Args:
            symbol: Trading symbol (e.g., "EURUSD")
            total_volume: Total position size in lots
            direction: "buy" or "sell"
            entry_price: Entry price (None for market order at current price)
            sl: Stop Loss price (same for all positions)
            tp_levels: List of TP prices (7 levels)
            tp_volumes: Optional list of volumes for each TP (must sum to total_volume)
            deviation: Price deviation in points
            magic: Magic number for order identification
        """

        symbol_info = self.get_symbol_info(symbol)
        if symbol_info is None:
            logger.error(f"Cannot get symbol info for {symbol}")
            return []

        # Determine order type and entry price
        if direction.lower() == "buy":
            order_type = self.mt5.ORDER_TYPE_BUY
            if entry_price is None:
                entry_price = symbol_info.ask
            else:
                # If entry is different from current price, use pending order
                if abs(entry_price - symbol_info.ask) > symbol_info.point * 10:
                    order_type = self.mt5.ORDER_TYPE_BUY_LIMIT if entry_price < symbol_info.ask else self.mt5.ORDER_TYPE_BUY_STOP
        else:
            order_type = self.mt5.ORDER_TYPE_SELL
            if entry_price is None:
                entry_price = symbol_info.bid
            else:
                if abs(entry_price - symbol_info.bid) > symbol_info.point * 10:
                    order_type = self.mt5.ORDER_TYPE_SELL_LIMIT if entry_price > symbol_info.bid else self.mt5.ORDER_TYPE_SELL_STOP

        # Calculate lot sizes for each TP
        lots = self.calculate_lots(total_volume, tp_volumes if tp_volumes else [])

        if len(lots) != len(tp_levels):
            logger.error(f"Number of lots ({len(lots)}) != number of TP levels ({len(tp_levels)})")
            return []

        results = []

        for i, (tp, lot) in enumerate(zip(tp_levels, lots)):
            comment = f"TP{i+1}/{len(tp_levels)}"

            result = self.place_market_order(
                symbol=symbol,
                volume=lot,
                order_type=order_type,
                price=entry_price,
                sl=sl,
                tp=tp,
                deviation=deviation,
                magic=magic,
                comment=comment
            )

            if result:
                results.append(result)
                logger.info(f"Order {i+1}/{len(tp_levels)} placed: Ticket={result['ticket']}, "
                          f"Volume={lot}, TP={tp}, SL={sl}")
            else:
                logger.error(f"Failed to place order {i+1}/{len(tp_levels)} for TP={tp}")

        return results

    def get_positions(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open positions"""
        positions = self.mt5.positions_get(symbol=symbol) if symbol else self.mt5.positions_get()
        if positions is None:
            return []
        return [
            {
                "ticket": pos.ticket,
                "symbol": pos.symbol,
                "type": "buy" if pos.type == 0 else "sell",
                "volume": pos.volume,
                "price_open": pos.price_open,
                "sl": pos.sl,
                "tp": pos.tp,
                "profit": pos.profit,
                "magic": pos.magic
            }
            for pos in positions
        ]

    def close_position(self, ticket: int, deviation: int = 20) -> bool:
        """Close a position by ticket"""
        position = self.mt5.positions_get(ticket=ticket)
        if not position:
            logger.error(f"Position {ticket} not found")
            return False

        pos = position[0]

        # Determine close order type
        if pos.type == self.mt5.POSITION_TYPE_BUY:
            order_type = self.mt5.ORDER_TYPE_SELL
            price = self.mt5.symbol_info_tick(pos.symbol).bid
        else:
            order_type = self.mt5.ORDER_TYPE_BUY
            price = self.mt5.symbol_info_tick(pos.symbol).ask

        request = {
            "action": self.mt5.TRADE_ACTION_DEAL,
            "symbol": pos.symbol,
            "volume": pos.volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "deviation": deviation,
            "magic": pos.magic,
            "comment": "Close position",
            "type_time": self.mt5.ORDER_TIME_GTC,
            "type_filling": self.mt5.ORDER_FILLING_IOC,
        }

        result = self.mt5.order_send(request)
        if result is None:
            logger.error(f"Close order failed: {self.mt5.last_error()}")
            return False

        if result.retcode != self.mt5.TRADE_RETCODE_DONE:
            logger.error(f"Close order rejected: {result.retcode}")
            return False

        logger.info(f"Position {ticket} closed at {result.price}")
        return True


def create_sample_config():
    """Create sample config files for user reference"""

    # YAML config (RECOMMENDED)
    yaml_config = """# MT5 Configuration File (YAML Format - RECOMMENDED)
# Save this as config.yaml

login: 12345678
password: "your_password_here"
server: "YourBroker-Server"
# Optional: specify MT5 terminal path
# terminal_path: "C:/\/Program Files/MetaTrader 5/terminal64.exe"

# Trading defaults (optional)
defaults:
  deviation: 20
  magic_number: 123456
"""

    # JSON config (Alternative)
    json_config = {
        "login": 12345678,
        "password": "your_password_here",
        "server": "YourBroker-Server",
        "terminal_path": None,
        "defaults": {
            "deviation": 20,
            "magic_number": 123456
        }
    }

    # .env config (Alternative)
    env_config = """# MT5 Environment Variables
# Save this as .env and use python-dotenv

MT5_LOGIN=12345678
MT5_PASSWORD=your_password_here
MT5_SERVER=YourBroker-Server
# MT5_TERMINAL_PATH=C:/Program Files/MetaTrader 5/terminal64.exe
"""

    return {
        "yaml": yaml_config,
        "json": json.dumps(json_config, indent=2),
        "env": env_config
    }


def main():
    parser = argparse.ArgumentParser(
        description="MT5 Python CLI Trading Bot - Multiple Take Profit Support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place order with 7 TP levels using YAML config:
  python mt5_trader.py --config config.yaml --symbol EURUSD --volume 0.35 \
    --direction buy --sl 1.0800 \
    --tp 1.0850 1.0900 1.0950 1.1000 1.1050 1.1100 1.1150 \
    --tp-volumes 0.05 0.05 0.05 0.05 0.05 0.05 0.05

  # Market order (entry at current price):
  python mt5_trader.py --config config.yaml --symbol XAUUSD --volume 0.1 \
    --direction sell --sl 1950.00 --tp 1900.00 1850.00

  # Generate sample config files:
  python mt5_trader.py --generate-config
        """
    )

    parser.add_argument("--config", type=str, help="Path to config file (YAML or JSON)")
    parser.add_argument("--symbol", type=str, help="Trading symbol (e.g., EURUSD)")
    parser.add_argument("--volume", type=float, help="Total trading volume in lots")
    parser.add_argument("--direction", choices=["buy", "sell"], help="Trade direction")
    parser.add_argument("--entry", type=float, help="Entry price (omit for market order)")
    parser.add_argument("--sl", type=float, help="Stop Loss price")
    parser.add_argument("--tp", type=float, nargs="+", help="Take Profit prices (space-separated)")
    parser.add_argument("--tp-volumes", type=float, nargs="+", help="Volume for each TP level")
    parser.add_argument("--deviation", type=int, default=20, help="Price deviation in points")
    parser.add_argument("--magic", type=int, default=123456, help="Magic number")
    parser.add_argument("--generate-config", action="store_true", help="Generate sample config files")
    parser.add_argument("--positions", action="store_true", help="Show open positions")
    parser.add_argument("--close", type=int, help="Close position by ticket number")

    args = parser.parse_args()

    # Generate sample configs
    if args.generate_config:
        configs = create_sample_config()

        Path("config.yaml").write_text(configs["yaml"], encoding="utf-8")
        Path("config.json").write_text(configs["json"], encoding="utf-8")
        Path(".env").write_text(configs["env"], encoding="utf-8")

        print("Sample config files generated:")
        print("  - config.yaml  (RECOMMENDED - human-readable)")
        print("  - config.json  (Alternative - machine-readable)")
        print("  - .env         (Alternative - environment variables)")
        print("\nPlease edit these files with your actual MT5 credentials.")
        return

    # Load config
    if not args.config:
        logger.error("Please provide --config file or use --generate-config to create one")
        sys.exit(1)

    config_path = Path(args.config)
    if not config_path.exists():
        logger.error(f"Config file not found: {config_path}")
        sys.exit(1)

    # Parse config based on extension
    if config_path.suffix in ['.yaml', '.yml']:
        config = MT5Config.from_yaml(str(config_path))
    elif config_path.suffix == '.json':
        config = MT5Config.from_json(str(config_path))
    else:
        logger.error("Config file must be .yaml, .yml, or .json")
        sys.exit(1)

    # Initialize trader
    trader = MT5Trader(config)
    if not trader.initialize():
        sys.exit(1)

    try:
        # Show positions
        if args.positions:
            positions = trader.get_positions(args.symbol)
            if not positions:
                print("No open positions found")
            else:
                print(f"\n{'Ticket':<12} {'Symbol':<10} {'Type':<6} {'Volume':<8} {'Entry':<12} {'SL':<12} {'TP':<12} {'Profit':<10}")
                print("-" * 90)
                for pos in positions:
                    print(f"{pos['ticket']:<12} {pos['symbol']:<10} {pos['type']:<6} "
                          f"{pos['volume']:<8} {pos['price_open']:<12.5f} "
                          f"{pos['sl']:<12.5f} {pos['tp']:<12.5f} {pos['profit']:<10.2f}")
            return

        # Close position
        if args.close:
            if trader.close_position(args.close):
                print(f"Position {args.close} closed successfully")
            else:
                print(f"Failed to close position {args.close}")
            return

        # Place order
        if not all([args.symbol, args.volume, args.direction, args.sl, args.tp]):
            logger.error("Missing required arguments: --symbol, --volume, --direction, --sl, --tp")
            sys.exit(1)

        print(f"\nPlacing {args.direction.upper()} order on {args.symbol}")
        print(f"Total Volume: {args.volume} lots")
        print(f"SL: {args.sl}")
        print(f"TP Levels ({len(args.tp)}): {args.tp}")
        if args.tp_volumes:
            print(f"TP Volumes: {args.tp_volumes}")
        print()

        results = trader.place_multiple_tp_order(
            symbol=args.symbol,
            total_volume=args.volume,
            direction=args.direction,
            entry_price=args.entry,
            sl=args.sl,
            tp_levels=args.tp,
            tp_volumes=args.tp_volumes,
            deviation=args.deviation,
            magic=args.magic
        )

        if results:
            print(f"\n✅ Successfully placed {len(results)} orders:")
            for r in results:
                print(f"  Ticket: {r['ticket']}, Volume: {r['volume']}, Price: {r['price']:.5f}, TP: {r['tp']:.5f}")
        else:
            print("\n❌ Failed to place orders")

    finally:
        trader.shutdown()


if __name__ == "__main__":
    main()
