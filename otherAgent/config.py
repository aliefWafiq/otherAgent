import configparser
from pathlib import Path
import typer
from otherAgent import __app_name__
import stat
import json

CONFIG_DIR_PATH = Path(typer.get_app_dir(__app_name__))
CONFIG_FILE_PATH = CONFIG_DIR_PATH / "config.ini"
HISTORY_FILE_PATH = CONFIG_DIR_PATH / "conversation_history.json"
SESSION_ID_FILE_PATH = CONFIG_DIR_PATH / "session_id.json"

def save_config(endpoint: str ,api_key: str, model: str) -> None:
    if CONFIG_DIR_PATH.exists() and HISTORY_FILE_PATH.exists() and SESSION_ID_FILE_PATH.exists():
        typer.secho(f"\nConfig already exist in {CONFIG_FILE_PATH}", fg=typer.colors.YELLOW)
    else:
        CONFIG_DIR_PATH.mkdir(parents=True, exist_ok=True)
        parser = configparser.ConfigParser()
        parser["agent"] = {"endpoint": endpoint, "api_key": api_key, "model": model}
        try:
            with CONFIG_FILE_PATH.open("w") as f:
                parser.write(f)
            with open(HISTORY_FILE_PATH, "w") as f:
                json.dump([], f)
            with open(SESSION_ID_FILE_PATH, "w") as f:
                json.dump([], f)

            CONFIG_FILE_PATH.chmod(stat.S_IREAD | stat.S_IWRITE)
            typer.secho(f"\nSetup done", fg=typer.colors.GREEN)
        except Exception as e:  
            pass