/**
 * Main page component
 * Home page for the Dota 2 Hero Pool Analyzer
 */

'use client';

import { useState } from 'react';
import SteamIdInput from './components/SteamIdInput';
import HeroPoolList from './components/HeroPoolList';
import LoadingSpinner from './components/LoadingSpinner';
import { HeroPoolFetchResult } from '@/lib/types/hero.types';

export default function HomePage() {
  const [results, setResults] = useState<HeroPoolFetchResult[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (steamIds: string[]) => {
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const response = await fetch('/api/hero-pools', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ steamIds }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to fetch hero pools');
      }

      if (data.success) {
        setResults(data.data);
      } else {
        setError(data.error || 'Unknown error occurred');
      }
    } catch (err) {
      console.error('Error fetching hero pools:', err);
      setError(
        err instanceof Error ? err.message : 'Failed to fetch hero pools'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-950 to-gray-900 py-12 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">
            Dota 2 Hero Pool Analyzer
          </h1>
          <p className="text-gray-400 text-lg">
            Analyze hero pools for 5 players to find the best team composition
          </p>
          <p className="text-gray-500 text-sm mt-2">
            Phase 1: Hero pool fetching and analysis
          </p>
        </div>

        {/* Input Form */}
        <div className="mb-12">
          <SteamIdInput onSubmit={handleSubmit} loading={loading} />
        </div>

        {/* Loading State */}
        {loading && (
          <div className="mb-12">
            <LoadingSpinner />
            <p className="text-center text-gray-400 mt-4">
              Fetching hero pools from OpenDota API...
            </p>
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <div className="max-w-2xl mx-auto mb-12">
            <div className="bg-red-900 bg-opacity-20 border border-red-900 rounded-lg p-6">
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
                  <div className="mt-2 text-sm text-gray-300">
                    <p>{error}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        {results && !loading && (
          <div className="mb-12">
            <HeroPoolList results={results} />
          </div>
        )}

        {/* Info Section */}
        {!results && !loading && (
          <div className="max-w-2xl mx-auto mt-12">
            <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
              <h2 className="text-xl font-bold text-white mb-4">
                How to use
              </h2>
              <ol className="list-decimal list-inside space-y-2 text-gray-400">
                <li>Enter 5 SteamID64 values (17 digits starting with 7656119)</li>
                <li>Click &quot;Analyze Hero Pools&quot; to fetch data</li>
                <li>View each player&apos;s hero statistics and win rates</li>
                <li>Heroes are filtered: 5+ games, played in last 6 months</li>
              </ol>

              <div className="mt-6 pt-6 border-t border-gray-800">
                <h3 className="text-lg font-semibold text-white mb-2">
                  Example Steam IDs
                </h3>
                <p className="text-gray-400 text-sm mb-2">
                  Try these professional player Steam IDs:
                </p>
                <ul className="space-y-1 text-gray-500 text-sm font-mono">
                  <li>76561198047011640 (Miracle-)</li>
                  <li>76561198131932277 (Arteezy)</li>
                  <li>76561198091935823 (s4)</li>
                  <li>76561198033560957 (Dendi)</li>
                  <li>76561198053867390 (Puppey)</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center mt-12 text-gray-500 text-sm">
          <p>Powered by OpenDota API</p>
        </div>
      </div>
    </main>
  );
}
