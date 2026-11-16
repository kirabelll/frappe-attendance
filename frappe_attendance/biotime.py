"""Small, paginated ZKBioTime API client."""
from datetime import datetime
from urllib.parse import urljoin

import requests


class BioTimeError(Exception):
    pass


class BioTimeClient:
    def __init__(self, base_url, username, password, timeout=20):
        self.base_url = base_url.rstrip("/") + "/"
        self.username = username
        self.password = password
        self.timeout = timeout
        self.session = requests.Session()

    def authenticate(self):
        response = self.session.post(urljoin(self.base_url, "jwt-api-token-auth/"),
            json={"username": self.username, "password": self.password}, timeout=self.timeout)
        if not response.ok:
            raise BioTimeError("BioTime authentication failed (HTTP {0})".format(response.status_code))
        token = response.json().get("token")
        if not token:
            raise BioTimeError("BioTime did not return an authentication token")
        self.session.headers.update({"Authorization": "JWT " + token, "Accept": "application/json"})

    def _get_all(self, path, params=None):
        if not self.session.headers.get("Authorization"):
            self.authenticate()
        url = urljoin(self.base_url, path.lstrip("/"))
        results = []
        while url:
            response = self.session.get(url, params=params, timeout=self.timeout)
            if response.status_code == 401:
                self.authenticate()
                response = self.session.get(url, params=params, timeout=self.timeout)
            if not response.ok:
                raise BioTimeError("BioTime request failed (HTTP {0})".format(response.status_code))
            payload = response.json()
            if isinstance(payload, list):
                results.extend(payload)
                break
            results.extend(payload.get("data") or payload.get("results") or [])
            url = payload.get("next")
            params = None
        return results

    def get_employees(self):
        return self._get_all("personnel/api/employees/", {"page_size": 1000})

    def get_transactions(self, start, end):
        params = {
            "start_time": _format_datetime(start),
            "end_time": _format_datetime(end),
            "page_size": 1000,
        }
        return self._get_all("iclock/api/transactions/", params)


def _format_datetime(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    return value.strftime("%Y-%m-%d %H:%M:%S")
