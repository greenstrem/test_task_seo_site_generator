import random
from datetime import datetime
from typing import List, Dict, Any


class MockDataGenerator:
    def __init__(self, logger=None):
        self.logger = logger
        self.games = [
            "CS:GO", "Dota 2", "LoL", "Valorant", "Rainbow 6 Siege"
        ]
        self.tournaments = [
            "PGL Major", "ESL Pro League", "DreamLeague", "BLAST Premier",
            "IEM Katowice", "LPL Spring", "VCT Challengers"
        ]
        self.teams = [
            ("Team Spirit", "https://via.placeholder.com/48/0000ff/ffffff?text=TS"),
            ("Natus Vincere", "https://via.placeholder.com/48/ffff00/000000?text=NAVI"),
            ("G2 Esports", "https://via.placeholder.com/48/000000/ffffff?text=G2"),
            ("FaZe Clan", "https://via.placeholder.com/48/ff0000/ffffff?text=FaZe"),
            ("Virtus.pro", "https://via.placeholder.com/48/008000/ffffff?text=VP"),
            ("OG", "https://via.placeholder.com/48/ffa500/000000?text=OG"),
            ("Team Liquid", "https://via.placeholder.com/48/00ffff/000000?text=TL"),
            ("Fnatic", "https://via.placeholder.com/48/ff6600/ffffff?text=Fnatic"),
        ]

    def generate_matches(
        self,
        date: datetime,
        status_distribution: Dict[str, float] = None
    ) -> List[Dict[str, Any]]:
        if status_distribution is None:
            statuses = ["not_started", "running", "finished", "canceled"]
            weights = [1, 1, 1, 1]
        else:
            statuses = list(status_distribution.keys())
            weights = list(status_distribution.values())

        matches = []
        num_matches = random.randint(8, 15)

        for _ in range(num_matches):
            team1, team2 = random.sample(self.teams, 2)
            status = random.choices(statuses, weights=weights)[0]
            hour = random.randint(0, 23)
            minute = random.choice([0, 15, 30, 45])
            match_time = date.replace(hour=hour, minute=minute, second=0, microsecond=0)

            match = {
                "name": f"{team1[0]} vs {team2[0]}",
                "begin_at": match_time.isoformat() + "Z",
                "game": random.choice(self.games),
                "tournament": random.choice(self.tournaments),
                "teams": [
                    {"name": team1[0], "logo": team1[1]},
                    {"name": team2[0], "logo": team2[1]}
                ],
                "status": status,
                "time": match_time.strftime("%d %b %Y, %H:%M UTC")
            }

            if status == "finished":
                match["score"] = f"{random.randint(0, 2)}:{random.randint(0, 2)}"

            matches.append(match)

        matches.sort(key=lambda x: x["begin_at"])
        return matches
