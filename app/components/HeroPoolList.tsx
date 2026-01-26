/**
 * Hero pool list component
 * Displays hero pools for all players in a grid layout
 */

'use client';

import { HeroPoolFetchResult } from '@/lib/types/hero.types';
import HeroPoolCard from './HeroPoolCard';

interface Props {
  results: HeroPoolFetchResult[];
}

export default function HeroPoolList({ results }: Props) {
  return (
    <div className="w-full max-w-7xl mx-auto">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-white">Hero Pool Analysis</h2>
        <p className="text-gray-400 text-sm mt-1">
          Showing heroes with 5+ games played in the last 6 months
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {results.map((result, index) => (
          <HeroPoolCard key={result.steamId || index} result={result} />
        ))}
      </div>
    </div>
  );
}
