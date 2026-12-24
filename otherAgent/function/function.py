import configparser
import stat
import typer
from otherAgent import __app_name__
from typing import Optional
from pathlib import Path
from otherAgent.function.components import check_file_not_exists
import json
import requests
from rich.text import Text
from rich.panel import Panel
from rich.console import Console

CONFIG_DIR_PATH = Path(typer.get_app_dir(__app_name__))
CONFIG_FILE_PATH = CONFIG_DIR_PATH / "config.ini"
HISTORY_FILE_PATH = CONFIG_DIR_PATH / "conversation_history.json"
SESSION_ID_FILE_PATH = CONFIG_DIR_PATH / "session_id.json"

console = Console()

def load_config() -> Optional[dict]:
    check_file_not_exists(CONFIG_FILE_PATH)
    
    parser = configparser.ConfigParser()
    parser.read(CONFIG_FILE_PATH)
    if "agent" not in parser:
        return None
    return dict(parser["agent"])

def load_history():
    check_file_not_exists(HISTORY_FILE_PATH)

    with open(HISTORY_FILE_PATH, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def load_session():
    check_file_not_exists(SESSION_ID_FILE_PATH)

    with open(SESSION_ID_FILE_PATH, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def get_endpoint(endpoint):
    try:
        response = requests.get(endpoint)
        response.raise_for_status()

        return response
    except requests.exceptions.HHTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
    except Exception as e:
        print(f"Other error occurred: {e}")

def get_models(endpoint):
    try:
        model_endpoint = f"{endpoint}/models"
        response = get_endpoint(model_endpoint)
        models = response.json()

        return models
    except:
        typer.secho("\nPlease make sure that the endpoint is valid", fg=typer.colors.RED)
        return "error"

def edit_config(endpoint: str, api_key: str, model: str) -> None:
    data = load_config()
    if data is None:
        return

    data.update({"endpoint": endpoint, "api_key": api_key, "model": model})

    parser = configparser.ConfigParser()
    parser["agent"] = data
    try:
        CONFIG_FILE_PATH.chmod(stat.S_IREAD | stat.S_IWRITE)
        with CONFIG_FILE_PATH.open("w") as f:
            parser.write(f)
        typer.secho(f"\nEdit done", fg=typer.colors.GREEN)
    except Exception as e:
        pass

def list_sessions():
    sessions = load_session()
    for s in sessions:
        console.print(
            Panel(
                Text.from_markup(f"{'Session id':<11}: {s}\n{'Title':<11}: {sessions[s]["title"]}\n{'Updated at':<11}: {sessions[s]["updated_at"]}"),
                border_style="cyan",
                padding=(1,1)
            )
        )

def commands(command):
    commands = {
        "/sessions": list_sessions
    }

    handler = commands.get(command)
    if handler:
        handler()
    else:
        print("Invalid command")