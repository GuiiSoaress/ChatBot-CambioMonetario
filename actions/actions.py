from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import requests

API_KEY = "226e3c254f662c61b0f66d2b"

# Normalização: palavras → código ISO
MOEDAS = {
    "dólar": "USD", "dolares": "USD", "dólares": "USD", "dollar": "USD",
    "real": "BRL", "reais": "BRL",
    "euro": "EUR", "euros": "EUR",
    "libra": "GBP", "libras": "GBP",
    "iene": "JPY", "ienes": "JPY",
    "peso": "ARS", "pesos": "ARS",
}

def normalizar(moeda: str) -> str:
    if not moeda:
        return None
    moeda = moeda.lower().strip()
    return MOEDAS.get(moeda, moeda.upper())


class ActionConverterMoeda(Action):
    def name(self):
        return "action_converter_moeda"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker, domain: dict):

        origem = normalizar(tracker.get_slot("moeda_origem"))
        destino = normalizar(tracker.get_slot("moeda_destino"))
        valor = tracker.get_slot("valor")

        print(">>> DEBUG slots:")
        print("    origem:", origem)
        print("    destino:", destino)
        print("    valor:", valor)

        # Tratar dados faltantes
        if not valor:
            dispatcher.utter_message(response="utter_pedir_valor")
            return []
        if not origem:
            dispatcher.utter_message(response="utter_pedir_moeda_origem")
            return []
        if not destino:
            dispatcher.utter_message(response="utter_pedir_moeda_destino")
            return []

        # Chamar a API
        url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair/{origem}/{destino}/{valor}"
        print(">>> URL chamada:", url)

        try:
            resp = requests.get(url)
            data = resp.json()
            print(">>> Resposta API:", data)

            if data["result"] == "success":
                convertido = data["conversion_result"]
                taxa = data["conversion_rate"]
                dispatcher.utter_message(
                    text=f"💱 {valor} {origem} = *{convertido:.2f} {destino}*\n"
                         f"(Taxa: 1 {origem} = {taxa} {destino})"
                )
            else:
                dispatcher.utter_message(text="❌ Não consegui obter a taxa. Verifique as moedas informadas.")
        except Exception as e:
            print(">>> ERRO:", e)
            dispatcher.utter_message(text=f"Erro ao consultar a API: {e}")

        return []


class ActionListarMoedas(Action):
    def name(self):
        return "action_listar_moedas"

    def run(self, dispatcher, tracker, domain):
        moedas = ", ".join(sorted(set(MOEDAS.values())))
        dispatcher.utter_message(text=f"🌍 Moedas suportadas: {moedas}")
        return []