/**
 * Core business logic for fetching hero pools
 */

import { OpenDotaService } from '../services/opendota.service';
import { RateLimiter } from '../utils/rate-limiter';
import { steamID64ToAccountID, validateSteamID64 } from '../utils/steam-id-converter';
import { SteamID64 } from '../types/steam.types';
import {
  HeroStats,
  PlayerHeroPool,
  HeroPoolFetchResult,
} from '../types/hero.types';
import { SteamIDError } from '../utils/errors';

export class HeroPoolFetcher {
  constructor(
    private openDotaService: OpenDotaService,
    private rateLimiter: RateLimiter
  ) {}

  /**
   * Fetch hero pools for multiple players (up to 5)
   *
   * @param steamIds - Array of SteamID64 strings (must be exactly 5)
   * @returns Array of results (success or error for each player)
   */
  async fetchHeroPools(steamIds: string[]): Promise<HeroPoolFetchResult[]> {
    // Validate input
    if (steamIds.length !== 5) {
      throw new Error('Must provide exactly 5 Steam IDs');
    }

    // Validate all Steam IDs
    for (const steamId of steamIds) {
      if (!validateSteamID64(steamId)) {
        throw new SteamIDError(`Invalid SteamID64 format: ${steamId}`);
      }
    }

    // Fetch hero pools concurrently using Promise.allSettled
    // This ensures partial success if some players fail
    const results = await Promise.allSettled(
      steamIds.map((steamId) => this.fetchPlayerHeroPool(steamId))
    );

    // Transform results to HeroPoolFetchResult format
    return results.map((result, index) => {
      const steamId = steamIds[index];

      if (result.status === 'fulfilled') {
        return {
          success: true,
          steamId,
          data: result.value,
        };
      } else {
        return {
          success: false,
          steamId,
          error: result.reason?.message || 'Unknown error occurred',
        };
      }
    });
  }

  /**
   * Fetch hero pool for a single player
   *
   * @param steamId - SteamID64 string
   * @returns Player's hero pool
   */
  private async fetchPlayerHeroPool(steamId: SteamID64): Promise<PlayerHeroPool> {
    // Convert Steam ID to Account ID
    const accountId = steamID64ToAccountID(steamId);

    // Wait for rate limiter token
    await this.rateLimiter.waitForToken();

    // Fetch hero data from OpenDota
    const heroes = await this.openDotaService.getPlayerHeroesWithMetadata(accountId);

    // Filter heroes: min 5 games, played in last 6 months
    const filteredHeroes = this.filterRecentHeroes(heroes);

    // Sort by games played (descending)
    filteredHeroes.sort((a, b) => b.gamesPlayed - a.gamesPlayed);

    // Calculate total games
    const totalGames = heroes.reduce((sum, hero) => sum + hero.gamesPlayed, 0);

    return {
      playerId: accountId,
      steamId64: steamId,
      heroes: filteredHeroes,
      totalGames,
      lastUpdated: new Date().toISOString(),
    };
  }

  /**
   * Filter heroes based on criteria:
   * - Minimum 5 games played
   * - Played within last 6 months
   *
   * @param heroes - Array of hero statistics
   * @returns Filtered array of heroes
   */
  private filterRecentHeroes(heroes: HeroStats[]): HeroStats[] {
    const sixMonthsAgo = new Date();
    sixMonthsAgo.setMonth(sixMonthsAgo.getMonth() - 6);

    return heroes.filter((hero) => {
      // Check minimum games
      if (hero.gamesPlayed < 5) {
        return false;
      }

      // Check last played date
      const lastPlayed = new Date(hero.lastPlayed);
      if (lastPlayed < sixMonthsAgo) {
        return false;
      }

      return true;
    });
  }
}

// Export configured singleton instance
import { openDotaService } from '../services/opendota.service';
import { rateLimiter } from '../utils/rate-limiter';

export const heroPoolFetcher = new HeroPoolFetcher(openDotaService, rateLimiter);
