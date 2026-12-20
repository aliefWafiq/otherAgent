import typer
from otherAgent import config, agent, __app_name__, __version__
import pyfiglet
from getpass import getpass
from rich.text import Text
from rich.panel import Panel
from rich.console import Console, Group
from rich.align import Align
from otherAgent.function import function

console = Console()
app = typer.Typer()

@app.command()
def setup() -> None:
    while True:
        banner = pyfiglet.figlet_format("WELCOME", font="larry3d")
        typer.secho(banner, fg=typer.colors.BRIGHT_BLUE)

        typer.secho("\nWhat do you want to use?", bold=True)
        typer.secho("1. Model")
        typer.secho("2. Provider (Endpoint & API key)")
        choice = input("Select > ")

        if choice == "1":
            print("MODEL")
        elif choice == "2":
            typer.secho("\nTime to setup the model you will use", bold=True)

            while True:
                endpoint = input("\nEnter the endpoint > ")
                models = function.get_models(endpoint)

                if not models == "error":
                    break

            typer.secho("\nHere are the models list :")

            j = 0
            for i in models["data"]:
                j += 1
                typer.secho(f"{j}. {i["id"]}")

            while True:
                model = input("\nSelect your model > ")

                try:
                    selected_model = models["data"][int(model) - 1]["id"]
                    break
                except Exception as e:
                    typer.secho("\nPlease select the model in the list", fg =typer.colors.RED)

            apikey = getpass("Enter API key > ")

        config.save_config(endpoint, apikey, selected_model)
        input("\nPress enter to exit...")

        return False

@app.command(name="editSetup")
def edit() -> None:
    while True:
        banner = pyfiglet.figlet_format("WELCOME", font="larry3d")
        typer.secho(banner, fg=typer.colors.BRIGHT_BLUE)

        typer.secho("\nWhat do you want to use?", bold=True)
        typer.secho("1. Model")
        typer.secho("2. Provider (Endpoint & API key)")
        choice = input("Select > ")
        
        if choice == "1":
            print("MODEL")
        elif choice == "2":
            typer.secho("\nTime to update your setup", bold=True)
        
            while True:
                endpoint = input("\nEnter the endpoint > ")
                models = function.get_models(endpoint)
        
                if not models == "error":
                    break
        
            typer.secho("\nHere are the models list :")
        
            j = 0
            for i in models["data"]:
                j += 1
                typer.secho(f"{j}. {i["id"]}")
        
            while True:
                model = input("\nSelect your model > ")
        
                try:
                    selected_model = models["data"][int(model) - 1]["id"]
                    break
                except Exception as e:
                    typer.secho("\nPlease select the model in the list", fg =typer.colors.RED)
        
            apikey = getpass("Enter API key > ")

        function.edit_config(endpoint, apikey, selected_model)

        input("\nPress enter to exit...")
        return False

@app.command(name="menu")
def menu() -> None:
    console.clear()
    # try:
    title = pyfiglet.figlet_format("Other Agent", font="smkeyboard")

    console.print(
        Panel(
            Group(
                Align.center(Text(title, style="bold cyan")),
                Align.center(Text("Type exit to end conversation", style="dim")),
            ),
            border_style="cyan",
            padding=(1, 3),
            expand=True,
        )
    )
        
    agent.handle_conversation()

    # except Exception as e:
    #     print(e)
    #     pass

def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"{__app_name__} v{__version__}")
        raise typer.Exit()

@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(None, "--version", callback=_version_callback)
):
    if ctx.invoked_subcommand is None:
        menu()