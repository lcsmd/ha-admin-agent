#!/usr/bin/env python3
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from config import Config
from ha_client import HomeAssistantClient
from llm_client import LLMClient
from agent import HomeAssistantAgent


console = Console()


def main():
    try:
        config = Config()
    except ValueError as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        console.print("\n[yellow]Please copy .env.example to .env and fill in your credentials.[/yellow]")
        sys.exit(1)
    
    console.print(Panel.fit(
        "[bold cyan]Home Assistant Natural Language Admin Agent[/bold cyan]\n"
        f"Connected to: {config.ha_url}\n"
        f"LLM Provider: {config.llm_provider} ({config.llm_model})",
        border_style="cyan"
    ))
    
    try:
        ha_client = HomeAssistantClient(config.ha_url, config.ha_token)
        
        if config.llm_provider == "openai":
            llm_client = LLMClient("openai", config.llm_model, api_key=config.openai_api_key)
        else:
            llm_client = LLMClient("ollama", config.llm_model, base_url=config.ollama_url)
        
        agent = HomeAssistantAgent(ha_client, llm_client)
        
        ha_config = ha_client.get_config()
        console.print(f"[green]✓[/green] Connected to Home Assistant v{ha_config.get('version', 'unknown')}")
        console.print(f"[green]✓[/green] Location: {ha_config.get('location_name', 'unknown')}\n")
        
    except Exception as e:
        console.print(f"[bold red]Connection Error:[/bold red] {e}")
        sys.exit(1)
    
    console.print("[dim]Type 'exit' or 'quit' to end the session, 'reset' to clear conversation history[/dim]\n")
    
    while True:
        try:
            user_input = Prompt.ask("[bold green]You[/bold green]")
            
            if not user_input.strip():
                continue
            
            if user_input.lower() in ["exit", "quit"]:
                console.print("[yellow]Goodbye![/yellow]")
                break
            
            if user_input.lower() == "reset":
                agent.reset_conversation()
                console.print("[yellow]Conversation history cleared.[/yellow]\n")
                continue
            
            console.print("\n[dim]Processing...[/dim]")
            response = agent.process_message(user_input)
            
            console.print(f"\n[bold cyan]Assistant:[/bold cyan] {response}\n")
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]\n")
            continue
        except Exception as e:
            console.print(f"\n[bold red]Error:[/bold red] {e}\n")


if __name__ == "__main__":
    main()
