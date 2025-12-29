'use client'

import { useLiveScores } from '@/hooks/useLiveScores'

export default function LiveScoresPage() {
  const { games, loading } = useLiveScores()

  if (loading) return <div className="p-8">Loading...</div>

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">🔴 Live Scores</h1>

      {games.length === 0 ? (
        <p className="text-gray-500">No games right now</p>
      ) : (
        <div className="grid gap-4">
          {games.map(game => (
            <div key={game.id} className="bg-gray-800 text-white rounded-lg p-4">
              <div className="flex justify-between items-center">
                <span>Game {game.nba_game_id}</span>
                <span className="text-2xl font-bold">
                  {game.away_score} - {game.home_score}
                </span>
                <span className="text-sm text-gray-400">
                  {game.status === 'live'
                    ? `Q${game.quarter} ${game.clock}`
                    : game.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}