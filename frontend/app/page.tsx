import Link from 'next/link'

export default function Home() {
  return (
    <main className="min-h-screen p-8">
      <h1 className="text-4xl font-bold mb-8">🏀 I Wonder Sports</h1>

      <div className="flex gap-4">
        <Link
          href="/rankings"
          className="bg-blue-500 text-white px-6 py-3 rounded-lg hover:bg-blue-600"
        >
          📊 Team Rankings
        </Link>
        <Link
          href="/live"
          className="bg-red-500 text-white px-6 py-3 rounded-lg hover:bg-red-600"
        >
          🔴 Live Scores
        </Link>
      </div>
    </main>
  )
}