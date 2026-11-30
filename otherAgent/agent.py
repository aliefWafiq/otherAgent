import requests
import typer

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