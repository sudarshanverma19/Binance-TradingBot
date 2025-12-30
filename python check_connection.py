from binance import Client

API_KEY = "Vy233MxJTYJUWQeuD4kIGL24itPsRdOwROBqqmIFg1uzEPzVjWlTxidTS5rYHavd"
API_SECRET = "WrlxMKcgo5X4ttwTniBdtl8NVYL6sQzT4KA0EJu6FjQCZWmdfw5orlb5YQW0BS6m"

client = Client(API_KEY, API_SECRET)
client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"

info = client.futures_account()
print(info["totalWalletBalance"])
