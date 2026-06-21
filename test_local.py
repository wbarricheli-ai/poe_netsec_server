import requests

url = "http://127.0.0.1:5000/poe"
payload = {"message": "link https://developer.cisco.com/meraki/api-v1/"}
res = requests.post(url, json=payload)
print(res.status_code, res.text)