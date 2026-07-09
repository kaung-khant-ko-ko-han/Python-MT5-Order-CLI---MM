# MT5 Python CLI Trading Bot - Multiple Take Profit

## Overview

This Python CLI tool allows you to place orders on MetaTrader 5 with **multiple Take Profit (TP) levels** and a single Stop Loss (SL).

## Key Features

- **Multiple TP Levels**: Place up to 7 (or more) TP levels by splitting the position into multiple orders
- **Partial Position Sizing**: Assign different lot sizes to each TP level
- **Single SL**: All positions share the same Stop Loss
- **Config File Support**: Store credentials securely in YAML/JSON files
- **CLI Interface**: Easy command-line usage

## Installation

```bash
pip install MetaTrader5 pyyaml
```

## Quick Start

### 1. Generate Config Files

```bash
python mt5_trader.py --generate-config
```

This creates:
- `config.yaml` (RECOMMENDED)
- `config.json` (Alternative)
- `.env` (Alternative)

### 2. Edit Config File

Open `config.yaml` and fill in your MT5 credentials:

```yaml
login: 12345678
password: "your_password"
server: "ICMarketsSC-Demo"
```

### 3. Place an Order with 7 TP Levels

```bash
python mt5_trader.py --config config.yaml --symbol EURUSD --volume 0.35   --direction buy --sl 1.0800   --tp 1.0850 1.0900 1.0950 1.1000 1.1050 1.1100 1.1150   --tp-volumes 0.05 0.05 0.05 0.05 0.05 0.05 0.05
```

### 4. View Open Positions

```bash
python mt5_trader.py --config config.yaml --positions --symbol EURUSD
```

### 5. Close a Position

```bash
python mt5_trader.py --config config.yaml --close 12345678
```

## How Multiple TP Works

Since MT5 doesn't natively support multiple TP levels on a single order, this bot uses the **multiple orders method**:

1. Your total volume (e.g., 0.35 lots) is split into smaller orders
2. Each order has its own TP level but shares the same SL
3. All orders use the same Magic Number for easy tracking
4. When a TP is hit, only that portion closes; the rest remain

Example with 7 TP levels:
```
Order 1: 0.05 lots, TP=1.0850, SL=1.0800
Order 2: 0.05 lots, TP=1.0900, SL=1.0800
Order 3: 0.05 lots, TP=1.0950, SL=1.0800
Order 4: 0.05 lots, TP=1.1000, SL=1.0800
Order 5: 0.05 lots, TP=1.1050, SL=1.0800
Order 6: 0.05 lots, TP=1.1100, SL=1.0800
Order 7: 0.05 lots, TP=1.1150, SL=1.0800
```

## Config File Comparison

| Format | Pros | Cons | Best For |
|--------|------|------|----------|
| **YAML** | Human-readable, comments supported | Needs pyyaml library | **RECOMMENDED** |
| **JSON** | Built-in support, widely used | No comments, strict syntax | Simple setups |
| **.env** | Standard for secrets, easy to load | Flat structure, no nesting | Environment-based |

## Security Best Practices

1. **Never commit config files to Git**
   ```bash
   echo "config.yaml" >> .gitignore
   echo "config.json" >> .gitignore
   echo ".env" >> .gitignore
   ```

2. **Restrict file permissions**
   ```bash
   chmod 600 config.yaml  # Linux/Mac
   ```
   On Windows: Right-click → Properties → Security → Remove all users except yourself

3. **Use a dedicated trading account** (not your main account)

4. **Test on demo first** before using live credentials

5. **Consider encrypting the config file** for production use

## Important Notes

- Your MT5 account must be in **Hedging Mode** to support multiple positions per symbol
- Most Forex brokers use Hedging Mode by default
- The bot uses `ORDER_FILLING_IOC` (Immediate or Cancel) for execution
- All orders share the same Magic Number for tracking

## Troubleshooting

| Error | Solution |
|-------|----------|
| "MT5 initialize failed" | Make sure MT5 terminal is running |
| "Order check rejected" | Check lot sizes, SL/TP distances, and margin |
| "Symbol not found" | Use the exact symbol name from your broker (e.g., EURUSD.s) |
| "Login failed" | Verify login, password, and server name |
