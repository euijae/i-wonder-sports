import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client
from nba_api.stats.endpoints import leaguestandings
from nba_api.stats.static import teams as nba_teams
import time

load_dotenv()

# Supabase client
supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

# NBA season runs Oct-June, so "2024" season = 2024-25
FIRST_SEASON = 1990
CURRENT_YEAR = datetime.now().year
CURRENT_MONTH = datetime.now().month

# If we're before October, the "current" season is last year's
CURRENT_SEASON = CURRENT_YEAR if CURRENT_MONTH >= 10 else CURRENT_YEAR - 1


def get_existing_seasons() -> set:
    """Get seasons already in database."""
    response = supabase.table("team_rankings").select("season").execute()
    return set(row["season"] for row in response.data)


def get_teams_map() -> dict:
    """Get mapping of external_id -> uuid from database."""
    response = supabase.table("teams").select("id, external_id").execute()
    return {row["external_id"]: row["id"] for row in response.data}


def seed_teams():
    """Seed all NBA teams into database."""
    print("Seeding teams...")

    all_teams = nba_teams.get_teams()

    for team in all_teams:
        team_data = {
            "external_id": team["id"],
            "league": "nba",
            "name": team["full_name"],
            "abbreviation": team["abbreviation"],
            "conference": "",  # Will be updated from standings
            "division": "",
        }

        # Upsert (insert or update)
        supabase.table("teams").upsert(
            team_data,
            on_conflict="league,external_id"
        ).execute()

    print(f"Seeded {len(all_teams)} teams")


def fetch_season_standings(season: int) -> list:
    """Fetch standings for a specific season from NBA API."""
    print(f"Fetching {season}-{str(season + 1)[2:]} season standings...")

    try:
        # NBA API uses season as "2024-25" format internally but accepts year
        standings = leaguestandings.LeagueStandings(
            league_id="00",
            season=str(season),
            season_type="Regular Season"
        )

        # Rate limiting - be nice to the API
        time.sleep(1)

        return standings.get_normalized_dict()["Standings"]

    except Exception as e:
        print(f"Error fetching season {season}: {e}")
        return []


def seed_rankings(seasons: list[int] = None, force: bool = False):
    """
    Seed rankings for specified seasons.

    Args:
        seasons: List of seasons to seed. If None, seeds all missing seasons.
        force: If True, re-seed even if season exists.
    """
    # Ensure teams exist first
    teams_map = get_teams_map()
    if not teams_map:
        seed_teams()
        teams_map = get_teams_map()

    # Determine which seasons to fetch
    existing_seasons = get_existing_seasons()

    if seasons is None:
        # Fetch all seasons from FIRST_SEASON to CURRENT_SEASON
        seasons = list(range(FIRST_SEASON, CURRENT_SEASON + 1))

    if not force:
        seasons = [s for s in seasons if s not in existing_seasons]

    if not seasons:
        print("No new seasons to seed.")
        return

    print(f"Seasons to seed: {seasons}")

    for season in seasons:
        standings = fetch_season_standings(season)

        if not standings:
            print(f"No data for season {season}, skipping...")
            continue

        # Update teams with conference/division info (from most recent data)
        # and insert rankings
        rankings_to_insert = []

        for team_standing in standings:
            external_id = team_standing["TeamID"]
            team_uuid = teams_map.get(external_id)

            if not team_uuid:
                print(f"Unknown team ID: {external_id}, skipping...")
                continue

            # Update team conference/division
            supabase.table("teams").update({
                "conference": team_standing["Conference"],
                "division": team_standing["Division"]
            }).eq("id", team_uuid).execute()

            # Prepare ranking data
            wins = team_standing["WINS"]
            losses = team_standing["LOSSES"]

            ranking_data = {
                "team_id": team_uuid,
                "season": season,
                "rank": team_standing["PlayoffRank"],  # Overall playoff seed
                "conference_rank": team_standing["ConferenceRecord"].split("-")[
                    0] if "ConferenceRecord" in team_standing else None,
                "wins": wins,
                "losses": losses,
                "win_pct": round(wins / (wins + losses), 3) if (wins + losses) > 0 else 0
            }

            rankings_to_insert.append(ranking_data)

        # Upsert rankings (handles duplicates)
        if rankings_to_insert:
            supabase.table("team_rankings").upsert(
                rankings_to_insert,
                on_conflict="team_id,season"
            ).execute()
            print(f"Seeded {len(rankings_to_insert)} team rankings for {season}")


def seed_latest():
    """Convenience function to seed only the current season."""
    seed_rankings(seasons=[CURRENT_SEASON], force=True)


def seed_all(force: bool = False):
    """Seed all seasons from 1999 to now."""
    seed_rankings(seasons=None, force=force)


# CLI interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Seed NBA rankings data")
    parser.add_argument(
        "--mode",
        choices=["all", "latest", "custom"],
        default="all",
        help="Seeding mode: all (1999-now), latest (current season), custom (specify years)"
    )
    parser.add_argument(
        "--seasons",
        type=int,
        nargs="+",
        help="Specific seasons to seed (e.g., --seasons 2022 2023 2024)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-seed even if data exists"
    )

    args = parser.parse_args()

    print(f"Current season: {CURRENT_SEASON}-{str(CURRENT_SEASON + 1)[2:]}")

    if args.mode == "all":
        seed_all(force=args.force)
    elif args.mode == "latest":
        seed_latest()
    elif args.mode == "custom" and args.seasons:
        seed_rankings(seasons=args.seasons, force=args.force)
    else:
        parser.print_help()