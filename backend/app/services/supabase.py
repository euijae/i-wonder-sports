from supabase import create_client, Client
from app.config import SUPABASE_URL, SUPABASE_SERVICE_KEY

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)


# Example: Insert a team
def insert_team(team_data: dict):
    return supabase.table("teams").insert(team_data).execute()


# Example: Update live game score
def update_game_score(nba_game_id: str, home_score: int, away_score: int, quarter: int, clock: str):
    return supabase.table("live_games").update({
        "home_score": home_score,
        "away_score": away_score,
        "quarter": quarter,
        "clock": clock,
        "status": "live",
        "updated_at": "now()"
    }).eq("nba_game_id", nba_game_id).execute()


# Example: Get all rankings for chart
def get_all_rankings():
    return supabase.table("team_rankings")\
        .select("*, teams(name, abbreviation)")\
        .order("season")\
        .execute()


# Example: Upsert (insert or update) rankings
def upsert_ranking(team_id: str, season: int, rank: int, wins: int, losses: int):
    return supabase.table("team_rankings").upsert({
        "team_id": team_id,
        "season": season,
        "rank": rank,
        "wins": wins,
        "losses": losses,
        "win_pct": round(wins / (wins + losses), 3) if (wins + losses) > 0 else 0
    }).execute()