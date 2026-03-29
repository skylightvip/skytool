"""
╔══════════════════════════════════════════════════════════════╗
║           SKYTOOL - KEY GENERATOR (OWNER ONLY)               ║
║                   by @SKYLIGHTVIP                            ║
╚══════════════════════════════════════════════════════════════╝

File ini HANYA untuk owner. Jangan distribusikan ke user.
"""

import json
import hashlib
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# ─────────────────────────────────────────────
#  KONFIGURASI OWNER — UBAH SESUAI KEBUTUHAN
# ─────────────────────────────────────────────
OWNER_PASSWORD  = "skylight2025"          # Password untuk masuk keygen
SECRET_SALT     = "SKYTOOL_VIP_SALT_X9"  # Salt rahasia — JANGAN UBAH setelah deploy
KEYS_FILE       = Path(__file__).parent / "keys.json"
MAX_DEVICES     = 1                       # Default: 1 device per key
# ─────────────────────────────────────────────

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    console = Console()
    USE_RICH = True
except ImportError:
    USE_RICH = False

def _print(msg, style=""):
    if USE_RICH and style:
        console.print(f"[{style}]{msg}[/{style}]")
    else:
        print(msg)

def _panel(content, title="", border="cyan"):
    if USE_RICH:
        console.print(Panel(content, title=f"[bold white]{title}[/bold white]", border_style=border, padding=(0,1)))
    else:
        print(f"\n{'='*50}\n{title}\n{'='*50}\n{content}\n")

# ══════════════════════════════════════════════
#  CORE FUNCTIONS
# ══════════════════════════════════════════════

def _load_keys() -> dict:
    if KEYS_FILE.exists():
        try:
            with open(KEYS_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def _save_keys(keys: dict):
    with open(KEYS_FILE, 'w') as f:
        json.dump(keys, f, indent=2)

def _sign_key(key_str: str, expired: str, max_devices: int) -> str:
    """Buat signature dari key agar tidak bisa dimanipulasi"""
    raw = f"{key_str}|{expired}|{max_devices}|{SECRET_SALT}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]

def create_key(key_name: str, days: int, max_devices: int = MAX_DEVICES, note: str = "") -> str:
    """
    Buat key baru.
    key_name : nama key yang kamu tentukan, misal SKY-VIP-001
    days      : berapa hari key berlaku (0 = permanent)
    """
    keys = _load_keys()

    key_str = key_name.upper().strip()

    if key_str in keys:
        _print(f"⚠️  Key '{key_str}' sudah ada!", "yellow")
        return None

    if days == 0:
        expired = "PERMANENT"
    else:
        expired = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")

    signature = _sign_key(key_str, expired, max_devices)

    keys[key_str] = {
        "expired"     : expired,
        "max_devices" : max_devices,
        "devices"     : [],        # list device_id yang sudah pakai key ini
        "created_at"  : datetime.now().strftime("%Y-%m-%d %H:%M"),
        "note"        : note,
        "signature"   : signature,
        "active"      : True
    }

    _save_keys(keys)
    return key_str

def revoke_key(key_str: str) -> bool:
    """Nonaktifkan key"""
    keys = _load_keys()
    key_str = key_str.upper().strip()
    if key_str not in keys:
        return False
    keys[key_str]["active"] = False
    _save_keys(keys)
    return True

def reset_devices(key_str: str) -> bool:
    """Reset device list (allow re-use on new device)"""
    keys = _load_keys()
    key_str = key_str.upper().strip()
    if key_str not in keys:
        return False
    keys[key_str]["devices"] = []
    _save_keys(keys)
    return True

def delete_key(key_str: str) -> bool:
    keys = _load_keys()
    key_str = key_str.upper().strip()
    if key_str not in keys:
        return False
    del keys[key_str]
    _save_keys(keys)
    return True

def list_keys():
    keys = _load_keys()
    if not keys:
        _print("  Belum ada key.", "dim")
        return

    if USE_RICH:
        table = Table(show_header=True, header_style="bold cyan", border_style="blue")
        table.add_column("Key",        style="bold white", min_width=16)
        table.add_column("Expired",    style="cyan",       min_width=12)
        table.add_column("Devices",    justify="center",   min_width=10)
        table.add_column("Status",     justify="center",   min_width=8)
        table.add_column("Note",       style="dim",        min_width=12)

        for k, v in keys.items():
            devices_used = len(v.get("devices", []))
            max_dev      = v.get("max_devices", 1)

            expired = v.get("expired", "?")
            if expired != "PERMANENT":
                try:
                    exp_dt = datetime.strptime(expired, "%Y-%m-%d")
                    if exp_dt < datetime.now():
                        expired_display = f"[red]{expired} ✗[/red]"
                    elif (exp_dt - datetime.now()).days <= 3:
                        expired_display = f"[yellow]{expired} ⚠[/yellow]"
                    else:
                        expired_display = f"[green]{expired}[/green]"
                except Exception:
                    expired_display = expired
            else:
                expired_display = "[magenta]PERMANENT[/magenta]"

            status = "[green]AKTIF[/green]" if v.get("active", True) else "[red]REVOKED[/red]"
            dev_display = f"{devices_used}/{max_dev}"

            table.add_row(k, expired_display, dev_display, status, v.get("note", ""))

        console.print(table)
    else:
        for k, v in keys.items():
            print(f"  {k} | Expired: {v['expired']} | Devices: {len(v.get('devices',[]))}/{v['max_devices']} | Active: {v['active']}")

# ══════════════════════════════════════════════
#  MENU OWNER
# ══════════════════════════════════════════════

def _banner():
    if USE_RICH:
        art = Text()
        art.append("  ╔══════════════════════════════════════════╗\n", style="bold cyan")
        art.append("  ║   ", style="bold cyan")
        art.append("SKYTOOL KEY GENERATOR", style="bold yellow")
        art.append("              ║\n", style="bold cyan")
        art.append("  ║   ", style="bold cyan")
        art.append("TELE : @SKYLIGHTVIP", style="bold magenta")
        art.append("              ║\n", style="bold cyan")
        art.append("  ╚══════════════════════════════════════════╝", style="bold cyan")
        console.print(art)
    else:
        print("\n=== SKYTOOL KEY GENERATOR ===\n")

def _menu():
    if USE_RICH:
        txt = Text()
        txt.append("  1.  ", style="bold green"); txt.append("➕  Buat Key Baru\n",      style="bold white")
        txt.append("  2.  ", style="bold green"); txt.append("📋  Lihat Semua Key\n",    style="bold white")
        txt.append("  3.  ", style="bold green"); txt.append("🔄  Reset Device Key\n",   style="bold white")
        txt.append("  4.  ", style="bold yellow");txt.append("🚫  Revoke Key\n",         style="bold white")
        txt.append("  5.  ", style="bold yellow");txt.append("🗑️   Hapus Key\n",          style="bold white")
        txt.append("  6.  ", style="bold red");   txt.append("🚪  Keluar",               style="bold white")
        console.print(Panel(txt, title="[bold white]MENU OWNER[/bold white]", border_style="blue", padding=(0,1)))
    else:
        print("\n1. Buat Key\n2. Lihat Keys\n3. Reset Device\n4. Revoke\n5. Hapus\n6. Keluar")

def main():
    _banner()
    print()

    # Login owner
    pw = input("  🔑 Password owner: ").strip()
    if pw != OWNER_PASSWORD:
        _print("  ❌ Password salah!", "bold red")
        sys.exit(1)

    _print("  ✅ Login berhasil!\n", "bold green")

    while True:
        _menu()
        try:
            choice = input("\n  📌 Pilih (1-6): ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if choice == "1":
            # Buat key baru
            print()
            _print("  FORMAT KEY BEBAS — contoh: SKY-VIP-001, USER-ALPHA-007, dll", "dim")
            key_name = input("  📝 Nama key   : ").strip()
            if not key_name:
                _print("  ❌ Key tidak boleh kosong", "red"); continue

            days_str = input("  📅 Expired (hari, 0=permanent): ").strip()
            try:
                days = int(days_str)
            except ValueError:
                _print("  ❌ Input tidak valid", "red"); continue

            devs_str = input(f"  📱 Max device (Enter={MAX_DEVICES}): ").strip()
            max_dev = int(devs_str) if devs_str.isdigit() else MAX_DEVICES

            note = input("  📌 Catatan (opsional): ").strip()

            result = create_key(key_name, days, max_dev, note)
            if result:
                exp_label = "PERMANENT" if days == 0 else f"{days} hari"
                if USE_RICH:
                    console.print(Panel(
                        f"[bold white]Key   :[/bold white] [bold yellow]{result}[/bold yellow]\n"
                        f"[bold white]Expired:[/bold white] [cyan]{exp_label}[/cyan]\n"
                        f"[bold white]Device :[/bold white] [cyan]max {max_dev}[/cyan]\n"
                        f"[bold white]Note   :[/bold white] [dim]{note or '-'}[/dim]",
                        title="[bold green]✅ Key Berhasil Dibuat[/bold green]",
                        border_style="green"
                    ))
                else:
                    print(f"\n✅ Key: {result} | Expired: {exp_label} | Device: {max_dev}")

        elif choice == "2":
            print()
            list_keys()

        elif choice == "3":
            key_name = input("  🔑 Key yang mau direset devicenya: ").strip().upper()
            if reset_devices(key_name):
                _print(f"  ✅ Device list untuk '{key_name}' berhasil direset!", "green")
            else:
                _print(f"  ❌ Key '{key_name}' tidak ditemukan", "red")

        elif choice == "4":
            key_name = input("  🔑 Key yang mau direvoke: ").strip().upper()
            konfirm = input(f"  ⚠️  Yakin revoke '{key_name}'? (y/N): ").strip().lower()
            if konfirm == 'y':
                if revoke_key(key_name):
                    _print(f"  ✅ Key '{key_name}' direvoke.", "yellow")
                else:
                    _print(f"  ❌ Key tidak ditemukan", "red")

        elif choice == "5":
            key_name = input("  🔑 Key yang mau dihapus: ").strip().upper()
            konfirm = input(f"  ⚠️  Yakin HAPUS PERMANEN '{key_name}'? (y/N): ").strip().lower()
            if konfirm == 'y':
                if delete_key(key_name):
                    _print(f"  ✅ Key '{key_name}' dihapus.", "red")
                else:
                    _print(f"  ❌ Key tidak ditemukan", "red")

        elif choice == "6":
            _print("\n  👋 Keluar dari Key Generator.", "dim")
            break
        else:
            _print("  ❌ Pilihan tidak valid", "red")

if __name__ == "__main__":
    main()
