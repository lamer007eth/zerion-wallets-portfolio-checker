import os
import re
import time
import requests

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

load_dotenv()

ZERION_API_KEY = os.getenv("ZERION_API_KEY", "").strip()
WALLETS_FILE = "wallets.txt"

ADDR_RE = re.compile(r"0x[a-fA-F0-9]{40}")

console = Console()

if not ZERION_API_KEY:
    console.print("[red]Ошибка:[/red] не найден ZERION_API_KEY в .env")
    raise SystemExit(1)

session = requests.Session()
session.headers.update({
    "accept": "application/json",
    "User-Agent": "wallet-checker/1.0",
})
session.auth = (ZERION_API_KEY, "")

def extract_addresses(text: str):
    seen = set()
    result = []
    for addr in ADDR_RE.findall(text):
        addr = addr.lower()
        if addr not in seen:
            seen.add(addr)
            result.append(addr)
    return result

def format_usd(value):
    return f"${value:,.2f}"

def shorten_wallet(addr: str):
    return f"{addr[:10]}...{addr[-6:]}"

def get_portfolio(address: str, max_retries: int = 5):
    url = f"https://api.zerion.io/v1/wallets/{address}/portfolio"

    for attempt in range(max_retries):
        try:
            r = session.get(url, params={"currency": "usd"}, timeout=30)

            if r.status_code == 200:
                data = r.json().get("data", {})
                attrs = data.get("attributes", {})

                total = attrs.get("positions_distribution_by_type", {}).get("wallet")
                by_chain = attrs.get("positions_distribution_by_chain", {}) or {}

                if total is None and by_chain:
                    total = 0.0
                    for _, value in by_chain.items():
                        try:
                            total += float(value)
                        except Exception:
                            pass

                return {
                    "total_usd": float(total or 0),
                    "by_chain": by_chain,
                }, None

            if r.status_code == 429:
                wait_time = 2 ** attempt
                console.print(f"[yellow]Rate limit[/yellow] для {address}, ждём {wait_time} сек...")
                time.sleep(wait_time)
                continue

            return None, f"HTTP {r.status_code}: {r.text[:200]}"

        except Exception as e:
            wait_time = 2 ** attempt
            console.print(f"[yellow]Ошибка запроса[/yellow] для {address}, ждём {wait_time} сек... {e}")
            time.sleep(wait_time)

    return None, "Слишком много 429 / не удалось получить ответ после ретраев"

def chains_to_str(by_chain: dict, min_value: float = 0.10, top_n: int = 4):
    items = []

    for chain, value in (by_chain or {}).items():
        try:
            value = float(value or 0)
            if value >= min_value:
                items.append((chain, value))
        except Exception:
            pass

    items.sort(key=lambda x: x[1], reverse=True)
    items = items[:top_n]

    if not items:
        return "-"

    return "\n".join(f"{chain} ({format_usd(value)})" for chain, value in items)

def main():
    if not os.path.exists(WALLETS_FILE):
        console.print(f"[red]Ошибка:[/red] файл [bold]{WALLETS_FILE}[/bold] не найден в текущей папке")
        console.print(f"Текущая папка: {os.getcwd()}")
        return

    with open(WALLETS_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    wallets = extract_addresses(content)

    if not wallets:
        console.print("[red]Кошельки не найдены[/red]")
        return

    console.print(Panel.fit(
        f"[bold]Файл:[/bold] {os.path.abspath(WALLETS_FILE)}\n"
        f"[bold]Найдено кошельков:[/bold] {len(wallets)}"
    ))

    results = []
    errors = []

    for i, wallet in enumerate(wallets, start=1):
        console.print(f"[cyan][{i}/{len(wallets)}][/cyan] Проверяю {wallet}")
        info, err = get_portfolio(wallet)

        if err:
            errors.append((wallet, err))
        else:
            results.append({
                "wallet": wallet,
                "total_usd": info["total_usd"],
                "by_chain": info["by_chain"] or {},
            })

        time.sleep(2.0)

    results.sort(key=lambda x: x["total_usd"], reverse=True)

    table = Table(title="Wallet Balances", show_lines=True)
    table.add_column("#", justify="right", no_wrap=True)
    table.add_column("Wallet", no_wrap=True)
    table.add_column("Balance", justify="right", no_wrap=True)
    table.add_column("Chains", overflow="fold")

    grand_total = 0.0

    for idx, row in enumerate(results, start=1):
        grand_total += row["total_usd"]
        table.add_row(
            str(idx),
            shorten_wallet(row["wallet"]),
            format_usd(row["total_usd"]),
            chains_to_str(row["by_chain"], min_value=0.10, top_n=4),
        )

    console.print()
    console.print(table)
    console.print()
    console.print(Panel.fit(
        f"[bold green]Успешно:[/bold green] {len(results)}/{len(wallets)}\n"
        f"[bold green]Суммарный баланс:[/bold green] {format_usd(grand_total)}"
    ))

    if errors:
        err_table = Table(title="Errors", show_lines=True)
        err_table.add_column("Wallet")
        err_table.add_column("Error")
        for wallet, err in errors:
            err_table.add_row(wallet, err[:200])
        console.print()
        console.print(err_table)

if __name__ == "__main__":
    main()