import os
from dotenv import load_dotenv
from supabase import create_client, Client
from nba_api.stats.endpoints import leaguestandings
import time

load_dotenv()

supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

FIRST_SEASON = 1990
LAST_SEASON = 2025


def get_teams_map() -> dict:
    """Get mapping of external_id -> uuid from database."""
    response = supabase.table("teams").select("id, external_id").execute()
    return {row["external_id"]: row["id"] for row in response.data}


def update_conference_rank(seasons: list[int] = None):
    """Update only conference_rank column for existing rankings."""

    teams_map = get_teams_map()

    if seasons is None:
        seasons = list(range(FIRST_SEASON, LAST_SEASON + 1))

    for season in seasons:
        print(f"Updating conference_rank for {season}-{str(season + 1)[2:]}...")

        try:
            standings = leaguestandings.LeagueStandings(
                league_id="00",
                season=str(season),
                season_type="Regular Season"
            )
            time.sleep(1)  # Rate limiting

            data = standings.get_normalized_dict()["Standings"]

        except Exception as e:
            print(f"  Error fetching {season}: {e}")
            continue

        updated = 0
        for team in data:
            team_uuid = teams_map.get(team["TeamID"])
            if not team_uuid:
                continue

            conf_rank = team.get("ConferenceRank")

            if conf_rank is None:
                continue

            print('yes')
            # Update only conference_rank for this team+season
            supabase.table("team_rankings").update({
                "conference_rank": conf_rank
            }).eq("team_id", team_uuid).eq("season", season).execute()

            updated += 1

        print(f"  Updated {updated} teams")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Update conference_rank column")
    parser.add_argument("--seasons", type=int, nargs="+", help="Specific seasons")

    args = parser.parse_args()

    update_conference_rank(seasons=args.seasons)
    print("Done!")
