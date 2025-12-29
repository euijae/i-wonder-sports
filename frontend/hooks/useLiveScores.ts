import { useEffect, useState } from 'react'
import { supabase } from '@/lib/supabase'
import { LiveGame } from '@/lib/types'

export function useLiveScores() {
  const [games, setGames] = useState<LiveGame[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Fetch initial data
    const fetchGames = async () => {
      const { data } = await supabase
        .from('live_games')
        .select('*')
        .in('status', ['live', 'scheduled'])
        .order('game_date')

      if (data) setGames(data)
      setLoading(false)
    }

    fetchGames()

    // Subscribe to realtime changes
    const channel = supabase
      .channel('live-games')
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'live_games' },
        (payload) => {
          if (payload.eventType === 'UPDATE') {
            setGames(prev =>
              prev.map(game =>
                game.id === payload.new.id
                  ? { ...game, ...payload.new }
                  : game
              )
            )
          }
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [])

  return { games, loading }
}