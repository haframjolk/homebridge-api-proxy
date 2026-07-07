#!/usr/bin/env python3

import urllib.request
import urllib.parse
import json
import datetime
from urllib.error import HTTPError
from flask import Flask, request, make_response

config = {}
with open("config.json") as f:
    config = json.load(f)

LOGIN_URL = urllib.parse.urljoin(config.get("homebridgeUrl"), "/api/auth/login")


class Authentication:
    access_token: str = None
    expires: datetime.datetime = None

    def __init__(self, access_token, expires):
        self.access_token = access_token
        self.expires = expires

    def is_valid(self):
        # Validate that token exists and is valid for at least 10 more seconds
        return self.access_token and self.expires and (
            self.expires >= datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=10)
        )


authentication = Authentication(None, None)


def authenticate():
    global authentication

    data = json.dumps({"username": config.get("username"), "password": config.get("password")})
    data = data.encode("utf-8")

    req = urllib.request.Request(LOGIN_URL, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req) as res:
        body = json.loads(res.read().decode())
        access_token = body.get("access_token")
        expires_in = body.get("expires_in")
        expiry_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=expires_in)
        authentication = Authentication(access_token=access_token, expires=expiry_time)

        return True


app = Flask(__name__)


@app.route("/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
def index(path):
    # Authenticate request
    apiKey = request.headers.get("Authorization")
    if not apiKey:
        return {"message": "Error: No API key provided"}, 401

    # Validate key if present
    apiKey = apiKey.removeprefix("Bearer ")
    if (apiKey != config.get("apiKey")):
        return {"message": "Error: Incorrect API key specified"}, 401

    # Use currently stored authentication token if valid
    if not authentication.is_valid():
        # Try to authenticate and return error if unsuccessful
        try:
            authenticate()
        except HTTPError as err:
            return {"message": f"Error in authentication: {err.status} {err.msg}."}, err.status

    # Forward request to Homebridge API with authentication token added
    data = request.get_data()
    dest_url = urllib.parse.urljoin(config.get("homebridgeUrl"), path)
    req = urllib.request.Request(dest_url,
                                 data=data,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {authentication.access_token}"},
                                 method=request.method)
    try:
        res = urllib.request.urlopen(req)
    except HTTPError as err:
        return {"message": f"Error: {err.status} {err.msg}"}, err.status
    else:
        with res:
            # If request to API is successful, forward response to the client
            body = res.read()
            response = make_response(body)
            response.headers["Content-Type"] = "application/json"

            return response, res.status


if __name__ == "__main__":
    app.run(debug=True, port=8582)
