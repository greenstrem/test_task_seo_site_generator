import requests
from typing import List, Dict, Any, Optional
from datetime import datetime


class PandaScoreClient:
    def __init__(self, token: str, logger=None):
        self.token = token
        self.logger = logger
        self.base_url = "https://api.pandascore.co"

    def fetch_matches(self, date: str) -> Optional[List[Dict[str, Any]]]:
        if not self.token:
            if self.logger:
                self.logger.warning("API токен не задан")
            return None

        start = f"{date}T00:00:00Z"
        end = f"{date}T23:59:59Z"
        url = f"{self.base_url}/matches"
        headers = {"Authorization": f"Bearer {self.token}"}
        params = {
            "range[begin_at]": f"{start},{end}",
            "sort": "begin_at",
            "per_page": 100
        }

        try:
            resp = requests.get(url, headers=headers, params=params, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                if self.logger:
                    self.logger.api(f"Получено {len(data)} матчей за {date}")
                return data
            else:
                if self.logger:
                    self.logger.warning(f"API вернул код {resp.status_code}")
                return None
        except Exception as e:
            if self.logger:
                self.logger.error(f"Ошибка при запросе к API: {e}")
            return None

    @staticmethod
    def transform_match(match: Dict[str, Any]) -> Dict[str, Any]:
        opponents = match.get("opponents", [])
        teams = []
        for opp in opponents:
            team = opp.get("opponent", {})
            teams.append({
                "name": team.get("name", "TBD"),
                "logo": team.get("image_url", "")
            })

        while len(teams) < 2:
            teams.append({"name": "TBD", "logo": ""})

        begin_at = match.get("begin_at", "")
        time_str = ""
        if begin_at:
            try:
                dt = datetime.fromisoformat(begin_at.replace("Z", "+00:00"))
                time_str = dt.strftime("%d %b %Y, %H:%M UTC")
            except:
                pass

        return {
            "name": match.get("name", "Матч"),
            "begin_at": begin_at,
            "game": match.get("videogame", {}).get("name", "Unknown"),
            "tournament": match.get("league", {}).get("name", "Турнир"),
            "teams": teams,
            "status": match.get("status", "not_started"),
            "time": time_str,
            "score": None
        }
