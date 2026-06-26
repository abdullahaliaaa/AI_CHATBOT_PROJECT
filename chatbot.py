# ============================================
#   RuleBot - Hybrid AI Chatbot
#   DecodeLabs AI Internship | Batch 2026
#   Developer: Muhammad
#   Architecture: Rule-Based + OpenRouter AI
# ============================================

import datetime
import time
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from openai import OpenAI
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.spinner import Spinner
from rich.live import Live
from rich import box
from pyfiglet import figlet_format
from colorama import init
from config import OPENROUTER_API_KEY, AI_MODEL, BOT_PERSONALITY, BOT_NAME
from responses import responses, exit_commands

# ============================================
#   INITIALIZE
# ============================================

init(autoreset=True)
console = Console()

# OpenRouter Client Setup
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# Conversation history
conversation_history = [
    {"role": "system", "content": BOT_PERSONALITY}
]

# ============================================
#   UI FUNCTIONS
# ============================================

def show_banner():
    console.clear()
    banner = figlet_format("RuleBot  AI", font="slant")
    console.print(f"[bold cyan]{banner}[/bold cyan]")

    info = Table.grid(padding=1)
    info.add_column(justify="center")
    info.add_row("[bold green]🤖 DecodeLabs AI Internship — Batch 2026[/bold green]")
    info.add_row("[bold yellow]⚡ Hybrid Mode: Rule-Based + OpenRouter AI[/bold yellow]")
    info.add_row(f"[dim]Session Started: {datetime.datetime.now().strftime('%d %b %Y | %I:%M %p')}[/dim]")

    console.print(Panel(
        info,
        border_style="cyan",
        box=box.DOUBLE,
        padding=(1, 4)
    ))
    print()

def display_user_message(msg):
    console.print(
        Panel(
            f"[bold white]{msg}[/bold white]",
            title="[bold yellow]👤 You[/bold yellow]",
            border_style="yellow",
            box=box.ROUNDED,
            padding=(0, 2)
        )
    )

def display_bot_message(msg, source="AI"):
    if source == "RULE":
        title = f"[bold cyan]🤖 {BOT_NAME} — ⚡ Rule Engine[/bold cyan]"
        border = "cyan"
    else:
        title = f"[bold green]🤖 {BOT_NAME} — 🧠 OpenRouter AI[/bold green]"
        border = "green"

    console.print(
        Panel(
            f"[bold white]{msg}[/bold white]",
            title=title,
            border_style=border,
            box=box.ROUNDED,
            padding=(0, 2)
        )
    )

def display_exit_message():
    print()
    console.print(Panel(
        "[bold cyan]Thanks for chatting! Session ended successfully. 👋[/bold cyan]\n"
        "[dim]DecodeLabs AI Internship — Project 1 Complete ✅[/dim]",
        border_style="green",
        box=box.DOUBLE,
        padding=(1, 4)
    ))
    print()

def show_thinking():
    with Live(Spinner("dots", text="[dim italic]RuleBot is thinking...[/dim italic]"),
              refresh_per_second=10, console=console):
        time.sleep(1.0)

# ============================================
#   CORE ENGINE
# ============================================

def get_rule_response(user_input):
    clean = user_input.lower().strip()

    # Exact match
    if clean in responses:
        return responses[clean]

    # Partial match
    for key in responses:
        if key in clean or clean in key:
            return responses[key]

    return None

def get_ai_response(user_input):
    try:
        conversation_history.append({
            "role": "user",
            "content": user_input
        })

        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=conversation_history,
            max_tokens=300,
        )

        reply = response.choices[0].message.content

        conversation_history.append({
            "role": "assistant",
            "content": reply
        })

        return reply

    except Exception as e:
        return f"⚠️ AI Error: {str(e)}"

def process_input(user_input):
    clean = user_input.lower().strip()

    # Exit check
    if clean in exit_commands:
        return "EXIT", "", ""

    # Rule-based first
    rule_reply = get_rule_response(user_input)
    if rule_reply:
        return "REPLY", rule_reply, "RULE"

    # Fallback to OpenRouter AI
    ai_reply = get_ai_response(user_input)
    return "REPLY", ai_reply, "AI"

# ============================================
#   MAIN LOOP
# ============================================

def main():
    show_banner()

    console.print(
        "[dim]💡 Tip: Type [bold]'help'[/bold] for commands | "
        "[bold]'exit'[/bold] to quit | "
        "Unknown questions → [bold green]AI answers![/bold green][/dim]"
    )
    print()

    while True:
        try:
            user_input = Prompt.ask("[bold yellow]You[/bold yellow]")

            if not user_input.strip():
                console.print("[dim red]⚠️  Please type something![/dim red]")
                continue

            print()
            display_user_message(user_input)
            show_thinking()

            status, reply, source = process_input(user_input)

            if status == "EXIT":
                display_bot_message(
                    "👋 Goodbye! It was great talking to you!", "RULE"
                )
                display_exit_message()
                break
            else:
                display_bot_message(reply, source)

            print()

        except KeyboardInterrupt:
            display_exit_message()
            break

# ============================================
#   ENTRY POINT
# ============================================

if __name__ == "__main__":
    main();