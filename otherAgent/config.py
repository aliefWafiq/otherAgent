import configparser
from pathlib import Path
import typer
from otherAgent import __app_name__
from typing import Optional
import stat
import json

CONFIG_DIR_PATH = Path(typer.get_app_dir(__app_name__))
CONFIG_FILE_PATH = CONFIG_DIR_PATH / "config.ini"

def save_config(endpoint: str ,api_key: str, model: str) -> None:
    if CONFIG_DIR_PATH.exists():
        typer.secho(f"\nConfig already exist in {CONFIG_FILE_PATH}", fg=typer.colors.YELLOW)
    else:
        CONFIG_DIR_PATH.mkdir(parents=True, exist_ok=True)
        parser = configparser.ConfigParser()
        parser["agent"] = {"endpoint": endpoint, "api_key": api_key, "model": model}
        try:
            with CONFIG_FILE_PATH.open("w") as f:
                parser.write(f)
            CONFIG_FILE_PATH.chmod(stat.S_IREAD | stat.S_IWRITE)
            typer.secho(f"\nSetup done", fg=typer.colors.GREEN)
        except Exception as e:  
            pass

def load_config() -> Optional[dict]:
    if not CONFIG_FILE_PATH.exists():
        typer.secho("\nPlease run otherAgent setup first", fg=typer.colors.RED)
        return None
    
    parser = configparser.ConfigParser()
    parser.read(CONFIG_FILE_PATH)
    if "agent" not in parser:
        return None
    return dict(parser["agent"])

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