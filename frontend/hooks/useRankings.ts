import { useEffect, useState } from 'react'
import { supabase } from '@/lib/supabase'
import { TeamRanking } from '@/lib/types'

export function useRankings() {
  const [rankings, setRankings] = useState<TeamRanking[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchRankings = async () => {
      const { data } = await supabase
        .from('team_rankings')
        .select('*, teams(name, abbreviation)')
        .order('season', { ascending: true })

      if (data) setRankings(data)
      setLoading(false)
    }

    fetchRankings()
  }, [])

  return { rankings, loading }
}