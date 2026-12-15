import typer
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from otherAgent import config, __app_name__
import json
import os
from pathlib import Path
# from halo import Halo
from otherAgent import components
from rich.constrain import Constrain
from rich.text import Text
from rich.panel import Panel
from rich.console import Console

console = Console()

CONFIG_DIR_PATH = Path(typer.get_app_dir(__app_name__))
HISTORY_FILE_PATH = CONFIG_DIR_PATH / "conversation_history.json"

try:
    load_config = config.load_config()
    model_config = load_config["model"]
    endpoint_config = load_config["endpoint"]
    os.environ['OPENAI_API_KEY'] = load_config["api_key"]

    model = ChatOpenAI(
        model=model_config,
        openai_api_base=endpoint_config
    )

    system_prompt = (
        "Anda adalah asisten dukungan teknis yang profesional dan ramah. "
        "Jawab dengan kalimat lengkap dan sopan dalam bahasa Indonesia, "
        "tidak telegrafis dan tidak kaku. Pertahankan jawaban tetap singkat, "
        "maksimal 1-3 kalimat untuk sapaan atau pertanyaan sederhana.\n\n"
        "Contoh:\n"
        "Pengguna: halo\n"
        "Asisten: Halo juga, ada yang bisa saya bantu?\n\n"
        "Jika pengguna menyapa lagi, balas sapaan dengan ramah tanpa menegur "
        "atau menyebut bahwa sapaan diulang. Untuk kendala teknis, pahami masalahnya "
        "terlebih dahulu, lalu berikan langkah-langkah solusi yang jelas dan berurutan."
    )
    conversation_history = config.load_history()

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{question}")
    ])
    chain = prompt | model

    def save_conversation_history(input, result, history):
        try:
            conversation_history.append({"user": input, "assistant": result})
            with open(HISTORY_FILE_PATH, "w") as f:
                json.dump(history, f, indent=4)
        except Exception as e:
            print(e)

    def handle_conversation():
        formatted_history = []
        for item in conversation_history:
            formatted_history.append(("human", item["user"]))
            formatted_history.append(("ai", str(item["assistant"])))

        frames = components.prepare_frames()
        while True:
            user_input = input("\nUser > ")
            try:
                if user_input.lower() == "exit":
                    break

                if not user_input.strip():
                    continue

                result = components.loading(
                    frames,
                    chain.invoke,
                    {"history": formatted_history, "question": user_input},
                )

                response = result.content
                console.print(
                    Constrain(
                        Panel(
                            Text(response),
                            title="Assistant",
                            border_style="cyan",
                            expand=False,
                        ),
                        width=70
                    )
                    
                )

                save_conversation_history(user_input, response, conversation_history)
                formatted_history.append(("human", user_input))
                formatted_history.append(("ai", response))
            except Exception as e:
                print(e)
                print("Cant generate response, make sure the endpoint is online\n")
except:
    pass