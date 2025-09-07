import requests
TOKEN = 'ВАШ_ТОКЕН_ОТ_BOTFATHER'
url = f'https://api.telegram.org/bot{'8264673799:AAGR-k0hWJ1Z-lPBjUichhi1xiYQhptHaho'}/getUpdates'
print(requests.get(url).json())