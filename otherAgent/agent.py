import typer
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from otherAgent import config, __app_name__
import json
import os
from pathlib import Path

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
        "Kamu adalah asisten ai yang proffesional, gunakan bahasa singkat dan efisien tapi tetap mudah dipahami."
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

        while True:
            user_input = input("User > ")
            if user_input.lower() == "exit":
                break

            if not user_input.strip():
                continue

            print("\nThinking...\n")

            result = chain.invoke({"history": formatted_history, "question": user_input})

            response = result.content
            print(f"Assistant > {response}\n")

            save_conversation_history(user_input, response, conversation_history)
            formatted_history.append(("human", user_input))
            formatted_history.append(("ai", response))
except:
    pass