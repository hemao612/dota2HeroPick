/**
 * Hero pool card component
 * Displays a single player's hero pool
 */

'use client';

import { HeroPoolFetchResult } from '@/lib/types/hero.types';

interface Props {
  result: HeroPoolFetchResult;
}

export default function HeroPoolCard({ result }: Props) {
  // Error state
  if (!result.success) {
    return (
      <div className="bg-gray-900 rounded-lg shadow-lg p-6 border border-red-900">
        <div className="flex items-start">
          <div className="flex-shrink-0">
            <svg
              className="h-6 w-6 text-red-500"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
          </div>
          <div className="ml-3">
            <h3 className="text-sm font-medium text-red-400">Error</h3>
            <div className="mt-2 text-sm text-gray-400">
              <p>Steam ID: {result.steamId}</p>
              <p className="mt-1">{result.error}</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const { data } = result;

  // Empty state (no heroes after filtering)
  if (data.heroes.length === 0) {
    return (
      <div className="bg-gray-900 rounded-lg shadow-lg p-6 border border-gray-800">
        <h3 className="text-lg font-bold text-white mb-2">
          Steam ID: {data.steamId64}
        </h3>
        <p className="text-gray-400 text-sm mb-4">
          Total Games: {data.totalGames}
        </p>
        <div className="text-center py-8">
          <p className="text-gray-500">
            No heroes found matching criteria (5+ games, played in last 6 months)
          </p>
        </div>
      </div>
    );
  }

  // Success state with heroes
  return (
    <div className="bg-gray-900 rounded-lg shadow-lg p-6 border border-gray-800 hover:border-red-900 transition-colors">
      <div className="mb-4">
        <h3 className="text-lg font-bold text-white mb-1">
          Player ID: {data.playerId}
        </h3>
        <p className="text-gray-400 text-sm">
          Steam ID: {data.steamId64}
        </p>
        <p className="text-gray-400 text-sm">
          Total Games: {data.totalGames.toLocaleString()}
        </p>
        <p className="text-gray-500 text-xs mt-1">
          Showing {data.heroes.length} heroes (5+ games, last 6 months)
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-800">
              <th className="text-left py-2 px-3 text-gray-400 font-medium">
                Hero
              </th>
              <th className="text-right py-2 px-3 text-gray-400 font-medium">
                Games
              </th>
              <th className="text-right py-2 px-3 text-gray-400 font-medium">
                Wins
              </th>
              <th className="text-right py-2 px-3 text-gray-400 font-medium">
                Win Rate
              </th>
            </tr>
          </thead>
          <tbody>
            {data.heroes.slice(0, 10).map((hero, index) => (
              <tr
                key={hero.heroId}
                className={`border-b border-gray-800 ${
                  index % 2 === 0 ? 'bg-gray-900' : 'bg-gray-850'
                }`}
              >
                <td className="py-2 px-3 text-white">{hero.heroName}</td>
                <td className="py-2 px-3 text-right text-gray-300">
                  {hero.gamesPlayed}
                </td>
                <td className="py-2 px-3 text-right text-gray-300">
                  {hero.wins}
                </td>
                <td
                  className={`py-2 px-3 text-right font-medium ${
                    hero.winRate >= 60
                      ? 'text-green-400'
                      : hero.winRate >= 50
                      ? 'text-yellow-400'
                      : 'text-red-400'
                  }`}
                >
                  {hero.winRate.toFixed(1)}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {data.heroes.length > 10 && (
          <p className="text-center text-gray-500 text-xs mt-4">
            Showing top 10 of {data.heroes.length} heroes
          </p>
        )}
      </div>
    </div>
  );
}
