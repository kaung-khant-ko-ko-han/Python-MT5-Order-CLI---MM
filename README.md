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

---

Here is the precise and detailed translation of the README.md file into Myanmar (Burmese).

---

[ဖိုင် အမည်]: README.md
[ဖိုင် စတင်သည့်နေရာ]

# MT5 Python CLI Trading Bot - အမြတ်ယူမှတ် (Take Profit) အများအပြား သတ်မှတ်နိုင်သော ကုန်သွယ်ရေးစနစ်

## ခြုံငုံသုံးသပ်ချက်

ဤ Python CLI ကိရိယာသည် MetaTrader 5 တွင် **အမြတ်ယူမှတ် (Take Profit - TP) အဆင့်များစွာ** နှင့် ဆုံးရှုံးမှုရပ်တန့်မှတ် (Stop Loss - SL) တစ်ခုတည်းကို သတ်မှတ်၍ အရောင်းအဝယ်ပြုလုပ်နိုင်စေရန် ဖန်တီးထားပါသည်။

## အဓိကအင်္ဂါရပ်များ

- **TP အဆင့်များစွာ** - အရောင်းအဝယ်တစ်ခုကို အပိုင်းပိုင်းခွဲခြင်းဖြင့် TP အဆင့် ၇ ခု (သို့) ထက်ပိုသော အဆင့်များကို သတ်မှတ်နိုင်သည်။
- **တစ်ပိုင်းချင်းစီအတွက် အရွယ်အစား သတ်မှတ်ခြင်း** - TP အဆင့်တစ်ခုစီအတွက် မတူညီသော အရောင်းအဝယ်ပမာဏ (lot size) များကို သတ်မှတ်ပေးနိုင်သည်။
- **SL တစ်ခုတည်း** - အပိုင်းပိုင်းခွဲထားသော အရောင်းအဝယ်အားလုံးသည် ဆုံးရှုံးမှုရပ်တန့်မှတ် (SL) တစ်ခုတည်းကိုသာ မျှဝေအသုံးပြုသည်။
- **ဖွဲ့စည်းပုံဖိုင် (Config File) ပံ့ပိုးမှု** - အကောင့်ဝင်ရောက်ရန် အထောက်အထားများကို YAML/JSON ဖိုင်များတွင် လုံခြုံစွာ သိမ်းဆည်းနိုင်သည်။
- **CLI အင်တာဖေ့စ်** - အသုံးပြုရလွယ်ကူသော Command-Line အင်တာဖေ့စ်ကို ပံ့ပိုးပေးထားသည်။

## တပ်ဆင်ခြင်း (Installation)

```bash
pip install MetaTrader5 pyyaml
```

## အမြန်စတင်အသုံးပြုခြင်း (Quick Start)

### ၁။ ဖွဲ့စည်းပုံဖိုင်များ (Config Files) ထုတ်လုပ်ခြင်း

```bash
python mt5_trader.py --generate-config
```

ဤ command သည် အောက်ပါဖိုင်များကို ဖန်တီးပေးပါမည်-
- `config.yaml` (အကြံပြုထားသည်)
- `config.json` (အခြားရွေးချယ်စရာ)
- `.env` (အခြားရွေးချယ်စရာ)

### ၂။ ဖွဲ့စည်းပုံဖိုင် (Config File) ကို ပြင်ဆင်ခြင်း

`config.yaml` ဖိုင်ကိုဖွင့်ပြီး သင်၏ MT5 အကောင့်အထောက်အထားများကို ဖြည့်သွင်းပါ-

```yaml
login: 12345678
password: "your_password"
server: "ICMarketsSC-Demo"
```

### ၃။ TP အဆင့် ၇ ခုဖြင့် အရောင်းအဝယ်တစ်ခု ပြုလုပ်ခြင်း

```bash
python mt5_trader.py --config config.yaml --symbol EURUSD --volume 0.35   --direction buy --sl 1.0800   --tp 1.0850 1.0900 1.0950 1.1000 1.1050 1.1100 1.1150   --tp-volumes 0.05 0.05 0.05 0.05 0.05 0.05 0.05
```

### ၄။ ဖွင့်ထားသော အရောင်းအဝယ်များ (Open Positions) ကို ကြည့်ရှုခြင်း

```bash
python mt5_trader.py --config config.yaml --positions --symbol EURUSD
```

### ၅။ အရောင်းအဝယ်တစ်ခုကို ပိတ်ခြင်း (Close)

```bash
python mt5_trader.py --config config.yaml --close 12345678
```

## Multiple TP အလုပ်လုပ်ပုံ သဘောတရား

MT5 သည် ပုံမှန်အားဖြင့် အရောင်းအဝယ်တစ်ခုတည်းတွင် TP အဆင့်များစွာကို သဘာဝအတိုင်း မပံ့ပိုးနိုင်သောကြောင့်၊ ဤ bot သည် **အရောင်းအဝယ်များစွာ ပြုလုပ်ခြင်းနည်းလမ်း (multiple orders method)** ကို အသုံးပြုထားပါသည်။

၁. သင်သတ်မှတ်ထားသော စုစုပေါင်းအရောင်းအဝယ်ပမာဏ (ဥပမာ - ၀.၃၅ လော့) ကို သေးငယ်သော အရောင်းအဝယ်များအဖြစ် ခွဲခြမ်းလိုက်ပါသည်။
၂. အရောင်းအဝယ်တစ်ခုစီတွင် ၎င်း၏ကိုယ်ပိုင် TP အဆင့်ရှိပြီး၊ အားလုံးအတွက် SL တစ်ခုတည်းကို မျှဝေအသုံးပြုပါသည်။
၃. အရောင်းအဝယ်အားလုံးသည် ခြေရာခံရလွယ်ကူစေရန် Magic Number တစ်ခုတည်းကို အသုံးပြုပါသည်။
၄. သတ်မှတ်ထားသော TP အဆင့်တစ်ခုသို့ ဈေးနှုန်းရောက်ရှိသောအခါ၊ ထို TP ပါရှိသော အပိုင်းတစ်ပိုင်းသာ ပိတ်သွားမည်ဖြစ်ပြီး ကျန်အပိုင်းများမှာ ဆက်လက်ရှိနေမည်ဖြစ်သည်။

TP အဆင့် ၇ ခုဖြင့် ဥပမာ-
```
အရောင်းအဝယ် ၁: 0.05 လော့, TP=1.0850, SL=1.0800
အရောင်းအဝယ် ၂: 0.05 လော့, TP=1.0900, SL=1.0800
အရောင်းအဝယ် ၃: 0.05 လော့, TP=1.0950, SL=1.0800
အရောင်းအဝယ် ၄: 0.05 လော့, TP=1.1000, SL=1.0800
အရောင်းအဝယ် ၅: 0.05 လော့, TP=1.1050, SL=1.0800
အရောင်းအဝယ် ၆: 0.05 လော့, TP=1.1100, SL=1.0800
အရောင်းအဝယ် ၇: 0.05 လော့, TP=1.1150, SL=1.0800
```

## ဖွဲ့စည်းပုံဖိုင် (Config File) ပုံစံများ နှိုင်းယှဉ်ချက်

| ပုံစံ | အားသာချက်များ | အားနည်းချက်များ | အကောင်းဆုံးအသုံးပြုရန် |
|--------|-------------|---------------|------------------------|
| **YAML** | လူဖတ်ရလွယ်ကူခြင်း၊ မှတ်ချက် (comments) ထည့်သွင်းနိုင်ခြင်း | pyyaml library လိုအပ်ခြင်း | **အကြံပြုထားသည်** |
| **JSON** | Python တွင် ပုံမှန်ပါရှိခြင်း၊ တွင်ကျယ်စွာအသုံးပြုခြင်း | မှတ်ချက်များ မထည့်သွင်းနိုင်ခြင်း၊ တင်းကျပ်သော syntax | ရိုးရှင်းသော ဆက်တင်များအတွက် |
| **.env** | လျှို့ဝှက်အချက်များအတွက် စံသတ်မှတ်ချက်၊ လွယ်ကူစွာ ဖတ်ယူနိုင်ခြင်း | ပြားချပ်သော ဖွဲ့စည်းပုံ၊ အထပ်ထပ်သတ်မှတ်၍မရခြင်း | Environment-based ဆက်တင်များအတွက် |

## လုံခြုံရေးဆိုင်ရာ အကောင်းဆုံးအလေ့အကျင့်များ (Security Best Practices)

၁. **ဖွဲ့စည်းပုံဖိုင်များကို Git သို့ ဘယ်တော့မျှ မတင်ပါနှင့်**
   ```bash
   echo "config.yaml" >> .gitignore
   echo "config.json" >> .gitignore
   echo ".env" >> .gitignore
   ```

၂. **ဖိုင်၏ ခွင့်ပြုချက်များ (Permissions) ကို ကန့်သတ်သတ်မှတ်ပါ**
   ```bash
   chmod 600 config.yaml  # Linux/Mac
   ```
   Windows တွင်: ဖိုင်ပေါ်တွင် Right-click → Properties → Security → သင်ကိုယ်တိုင်မှလွဲ၍ အခြားအသုံးပြုသူများအားလုံးကို ဖယ်ရှားပါ။

၃. **သင်၏အဓိကအကောင့်မဟုတ်ဘဲ သီးသန့်ကုန်သွယ်ရေးအကောင့် (dedicated trading account) ကို အသုံးပြုပါ။**

၄. **အသက်ဝင်သော (live) အကောင့်တွင် အသုံးမပြုမီ သရုပ်ပြအကောင့် (demo account) ဖြင့် စမ်းသပ်ပါ။**

၅. **လုပ်ငန်းသုံးအတွက် ဖွဲ့စည်းပုံဖိုင်ကို စာဝှက်ခြင်း (encrypt) ပြုလုပ်ရန် စဉ်းစားပါ။**

## အရေးကြီးမှတ်ချက်များ (Important Notes)

- သင်၏ MT5 အကောင့်သည် Symbol တစ်ခုတည်းအတွက် အရောင်းအဝယ်များစွာကို ပံ့ပိုးပေးနိုင်ရန် **Hedging Mode** တွင် ရှိရမည်ဖြစ်ပါသည်။
- Forex ပွဲစားအများစုသည် ပုံမှန်အားဖြင့် Hedging Mode ကို အသုံးပြုကြသည်။
- ဤ bot သည် အရောင်းအဝယ်များကို ဆောင်ရွက်ရန်အတွက် `ORDER_FILLING_IOC` (Immediate or Cancel) ကို အသုံးပြုထားပါသည်။
- အရောင်းအဝယ်အားလုံးကို ခြေရာခံရန်အတွက် Magic Number တစ်ခုတည်းကို မျှဝေအသုံးပြုပါသည်။

## ပြဿနာဖြေရှင်းခြင်း (Troubleshooting)

| အမှား (Error) | ဖြေရှင်းနည်း (Solution) |
|-------------|------------------------|
| "MT5 initialize failed" | MT5 terminal ကိုဖွင့်ထားကြောင်း သေချာစေပါ။ |
| "Order check rejected" | အရောင်းအဝယ်ပမာဏ (lot size), SL/TP အကွာအဝေးများနှင့် အာမခံငွေ (margin) ကို စစ်ဆေးပါ။ |
| "Symbol not found" | သင်၏ပွဲစားထံမှ တိကျသော symbol အမည်ကို အသုံးပြုပါ (ဥပမာ - EURUSD.s)။ |
| "Login failed" | login, password နှင့် server အမည်ကို အတည်ပြုစစ်ဆေးပါ။ |
