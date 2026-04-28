# Zerion Wallets Portfolio Checker 💼🔎

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Zerion](https://img.shields.io/badge/API-Zerion-purple)
![EVM](https://img.shields.io/badge/EVM-Wallets-orange)
![Type](https://img.shields.io/badge/Type-Portfolio%20Checker-green)
![CLI](https://img.shields.io/badge/Interface-CLI-lightgrey)

A lightweight Python CLI tool for checking **EVM wallet portfolio balances** using the **Zerion API**.

The script reads wallet addresses from `wallets.txt`, fetches portfolio values in USD, shows top chains per wallet, sorts wallets by total balance, and prints a clean Rich table in the terminal.

---

## ✨ Features

- 🔎 Extracts EVM addresses from `wallets.txt`
- 💰 Fetches total portfolio value in USD
- 🌐 Shows top chains per wallet
- 📊 Sorts wallets by balance
- 🧮 Calculates grand total
- 🖥️ Clean terminal UI with Rich tables
- 🔁 Handles Zerion rate limits with retries
- 🛡️ Keeps API key and wallet list out of GitHub

---

## 📁 Project structure

```text
zerion-wallets-portfolio-checker/
├─ wallets_checker.py
├─ requirements.txt
├─ .env.example
├─ wallets.example.txt
├─ .gitignore
└─ README.md
```

---

## 🚀 Quick start

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

---

### 2) Create `.env`

Copy:

```text
.env.example → .env
```

Add your Zerion API key:

```env
ZERION_API_KEY=your_zerion_api_key_here
```

---

### 3) Add wallets

Copy:

```text
wallets.example.txt → wallets.txt
```

Example:

```text
0x0000000000000000000000000000000000000001
0x0000000000000000000000000000000000000002
0x0000000000000000000000000000000000000003
```

You can paste wallets in any text format — the script automatically extracts valid `0x...` EVM addresses.

---

### 4) Run

```bash
python wallets_checker.py
```

---

## 🖥️ Output example

```text
Wallet Balances

#   Wallet              Balance        Chains
1   0x12345678...abcd   $1,245.77      ethereum ($900.12)
                                      base ($210.33)
                                      arbitrum ($135.32)

2   0x98765432...dcba   $502.41        polygon ($300.00)
                                      optimism ($202.41)
```

Summary:

```text
Успешно: 12/12
Суммарный баланс: $8,420.55
```

---

## ⚙️ How it works

1. Loads `ZERION_API_KEY` from `.env`
2. Reads wallet addresses from `wallets.txt`
3. Extracts valid EVM addresses via regex
4. Requests wallet portfolio data from Zerion API
5. Handles `429` rate limits with exponential backoff
6. Prints sorted results in a Rich table

---

## 🔐 Security

Do not commit:

```text
.env
wallets.txt
```

Use public templates instead:

```text
.env.example
wallets.example.txt
```

---

## 📦 Requirements

```text
requests
python-dotenv
rich
```

---

## 📡 Use cases

- Multi-wallet portfolio checks
- Airdrop wallet audits
- Farming wallet overview
- EVM portfolio monitoring
- Quick balance sorting by USD value

---

## ⚠️ Disclaimer

For monitoring and automation purposes only.  
Always verify API results before making financial decisions.