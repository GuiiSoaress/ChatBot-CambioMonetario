import requests

API_KEY = "226e3c254f662c61b0f66d2b"  # <- substitua pela sua chave real

url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair/BRL/USD/10"
r = requests.get(url)

print("Status:", r.status_code)
print("Resposta:", r.text)  