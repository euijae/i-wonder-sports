'use client'

import { useRankings } from '@/hooks/useRankings'

export default function RankingsPage() {
  const { rankings, loading } = useRankings()

  if (loading) return <div className="p-8">Loading...</div>

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">📊 Team Rankings</h1>

      {rankings.length === 0 ? (
        <p className="text-gray-500">No rankings data yet</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full bg-gray-800 text-white rounded-lg">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="px-4 py-3 text-left">Season</th>
                <th className="px-4 py-3 text-left">Team</th>
                <th className="px-4 py-3 text-left">Rank</th>
                <th className="px-4 py-3 text-left">W</th>
                <th className="px-4 py-3 text-left">L</th>
                <th className="px-4 py-3 text-left">Win %</th>
              </tr>
            </thead>
            <tbody>
              {rankings.map(r => (
                <tr key={r.id} className="border-b border-gray-700">
                  <td className="px-4 py-3">{r.season}</td>
                  <td className="px-4 py-3">{r.teams?.abbreviation || '-'}</td>
                  <td className="px-4 py-3">{r.rank}</td>
                  <td className="px-4 py-3">{r.wins}</td>
                  <td className="px-4 py-3">{r.losses}</td>
                  <td className="px-4 py-3">{(r.win_pct * 100).toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}