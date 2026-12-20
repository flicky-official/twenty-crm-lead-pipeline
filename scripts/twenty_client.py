"""Minimal Twenty API client (standard library only).

The API key is read from the TWENTY_API_KEY environment variable and is never printed.
"""
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:3010"


class TwentyError(RuntimeError):
    pass


class Client:
    def __init__(self, base_url=None, api_key=None):
        self.base_url = (base_url or os.environ.get("TWENTY_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self._key = api_key or os.environ.get("TWENTY_API_KEY")
        if not self._key:
            raise TwentyError("TWENTY_API_KEY is not set in the environment")

    def _request(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.base_url + path, data=data, method=method)
        req.add_header("Authorization", "Bearer " + self._key)
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode() or "null")
        except urllib.error.HTTPError as exc:
            raise TwentyError("HTTP %d for %s %s" % (exc.code, method, path)) from None
        except urllib.error.URLError as exc:
            raise TwentyError("Cannot reach %s: %s" % (self.base_url, exc.reason)) from None

    def list_objects(self):
        return self._request("GET", "/rest/metadata/objects")["data"]

    def find_object(self, name_singular):
        for obj in self.list_objects():
            if obj["nameSingular"] == name_singular:
                return obj
        raise TwentyError("object not found: " + name_singular)

    def create_field(self, payload):
        return self._request("POST", "/rest/metadata/fields", payload)

    def graphql(self, query, variables=None):
        out = self._request("POST", "/metadata", {"query": query, "variables": variables or {}})
        if out.get("errors"):
            raise TwentyError("GraphQL error: " + str(out["errors"][0].get("message", "unknown")))
        return out["data"]


def log(msg):
    print(msg, file=sys.stdout)
