# Homebridge API Proxy

A simple Flask-based proxy that allows for querying authenticated endpoints in the Homebridge Swagger API without making separate authentication requests.

## Setup

Clone the repo:

```sh
git clone https://github.com/haframjolk/homebridge-api-proxy.git
```

Copy `config.example.json` to `config.json` and edit all values to match your configuration. You can generate a random API key via the following command:

```sh
python3 -c 'import secrets; print(secrets.token_hex(32))'
```

## Running

Run the proxy server with the following command:

```sh
uv run gunicorn app:app
```

By default, the server will listen on `127.0.0.1:8582`. The address and port can be changed by editing `gunicorn.conf.py`.

## Usage

Point your Homebridge Swagger API requests towards the proxy address (by default `http://127.0.0.1:8582`) and provide the API key present in `config.json`, via the `Authorization` header. For example, to query `/api/status/homebridge` via curl, you would make the following request:

```sh
curl --request GET \
  --url http://127.0.0.1:8582/api/status/homebridge \
  --header 'Authorization: Bearer [your API key here]' \
  --header 'Content-Type: application/json'
```
