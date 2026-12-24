import typer
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from otherAgent import __app_name__
import json
import os
from pathlib import Path
# from halo import Halo
from otherAgent.function import components, function
from rich.constrain import Constrain
from rich.text import Text
from rich.panel import Panel
from rich.console import Console

console = Console()

CONFIG_DIR_PATH = Path(typer.get_app_dir(__app_name__))
HISTORY_FILE_PATH = CONFIG_DIR_PATH / "conversation_history.json"
SESSION_ID_FILE_PATH = CONFIG_DIR_PATH / "session_id.json"

try:
    load_config = function.load_config()
    model_config = load_config["model"]
    endpoint_config = load_config["endpoint"]
    os.environ['OPENAI_API_KEY'] = load_config["api_key"]

    current_session = components.create_session()
    session_id = list(current_session.keys())[0]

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
    load_conversation_history = function.load_history()
    session_id_index = function.load_session()

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{question}")
    ])
    chain = prompt | model

    def create_message_sesion(id, data, title):
        try:
            session_id_index[id] = {
                "title": title,
                "directory": data["directory"],
                "created_at": data["created_at"],
                "updated_at": data["updated_at"]
            }

            load_conversation_history[id] = data
            load_conversation_history[id]["title"] = title

            with open(HISTORY_FILE_PATH, "w") as f:
                json.dump(load_conversation_history, f, indent=4)
            with open(SESSION_ID_FILE_PATH, "w") as f:
                json.dump(session_id_index, f, indent=4)
        except Exception as e:
            print(e)

    def save_conversation_history(input, result):
        try:
            message = current_session[session_id]['messages']
            current_session[session_id]["messages"].append({
                "message_id": len(message) + 1,
                "user": input, 
                "assistant": result
            })
            with open(HISTORY_FILE_PATH, "w") as f:
                json.dump(load_conversation_history, f, indent=4)
        except Exception as e:
            print(e)

    def make_summary(frames, formatted_history):
        try:
            messages = current_session[session_id]["messages"]
            last_id = len(messages)

            if last_id == 0:
                return
            else:
                result = components.loading(
                    frames,
                    chain.invoke,
                    {"history": formatted_history, "question": f"buatlah ringkasan dari apa saja yang dibahas pada percakapan ini{messages}"},
                )
                response = result.content

                load_conversation_history[session_id]["summary_up_to"] = last_id
                load_conversation_history[session_id]["summary"] = response
                with open(HISTORY_FILE_PATH, "w") as f:
                    json.dump(load_conversation_history, f, indent=4)
        except Exception as e:
            print(e)

    def handle_conversation():
        formatted_history = []
        for item in current_session[session_id]['messages']:
            formatted_history.append(("human", item["user"]))
            formatted_history.append(("ai", str(item["assistant"])))

        frames = components.prepare_frames()
        while True:
            # try:
                try:
                    user_input = input("\nUser > ")
                    if user_input.lower() == "exit":
                        make_summary(frames, formatted_history)
                        break
                    elif user_input.lower().startswith("/"):
                        function.commands(user_input.lower())
                        continue
                    else:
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

                        if session_id not in load_conversation_history:
                            create_message_sesion(session_id, current_session[session_id], user_input)
                
                        save_conversation_history(user_input, response)
                        formatted_history.append(("human", user_input))
                        formatted_history.append(("ai", response))
                except KeyboardInterrupt:
                    make_summary(frames, formatted_history)
                    break
            # except Exception as e:
            #     print("Cant generate response, make sure the endpoint is online\n")
except Exception as e:
    print(e)
    pass