/**
 * OpenDota API service
 * Handles all interactions with the OpenDota API
 */

import { AxiosInstance } from 'axios';
import { createAPIClient, withRetry } from './api-client';
import { AccountID } from '../types/steam.types';
import {
  OpenDotaHeroResponse,
  OpenDotaHeroMetadata,
} from '../types/api.types';
import { HeroStats } from '../types/hero.types';

export class OpenDotaService {
  private client: AxiosInstance;
  private heroMetadataCache: Map<number, string> | null = null;

  constructor(apiUrl?: string) {
    const baseURL = apiUrl || process.env.OPENDOTA_API_URL || 'https://api.opendota.com/api';
    this.client = createAPIClient(baseURL);
  }

  /**
   * Fetch hero statistics for a player
   *
   * @param accountId - OpenDota account ID
   * @returns Array of hero statistics
   */
  async getPlayerHeroes(accountId: AccountID): Promise<OpenDotaHeroResponse[]> {
    return withRetry(async () => {
      const response = await this.client.get<OpenDotaHeroResponse[]>(
        `/players/${accountId}/heroes`
      );
      return response.data;
    });
  }

  /**
   * Fetch and cache hero metadata (ID to name mapping)
   * This is called once and cached for the lifetime of the service
   *
   * @returns Map of hero ID to localized name
   */
  async getHeroMetadata(): Promise<Map<number, string>> {
    // Return cached data if available
    if (this.heroMetadataCache) {
      return this.heroMetadataCache;
    }

    // Fetch hero metadata
    const heroes = await withRetry(async () => {
      const response = await this.client.get<OpenDotaHeroMetadata[]>('/heroes');
      return response.data;
    });

    // Build cache: hero ID -> localized name
    this.heroMetadataCache = new Map(
      heroes.map((hero) => [hero.id, hero.localized_name])
    );

    return this.heroMetadataCache;
  }

  /**
   * Transform raw OpenDota API response to domain types
   *
   * @param raw - Raw API response
   * @param heroName - Localized hero name from metadata
   * @returns Transformed hero statistics
   */
  transformHeroData(raw: OpenDotaHeroResponse, heroName: string): HeroStats {
    const winRate = raw.games > 0 ? (raw.win / raw.games) * 100 : 0;

    return {
      heroId: raw.hero_id,
      heroName,
      gamesPlayed: raw.games,
      wins: raw.win,
      winRate: Math.round(winRate * 100) / 100, // Round to 2 decimal places
      lastPlayed: new Date(raw.last_played * 1000).toISOString(), // Convert Unix timestamp to ISO string
    };
  }

  /**
   * Fetch complete hero pool for a player with metadata
   *
   * @param accountId - OpenDota account ID
   * @returns Array of hero statistics with names
   */
  async getPlayerHeroesWithMetadata(accountId: AccountID): Promise<HeroStats[]> {
    // Fetch both in parallel
    const [rawHeroes, heroMetadata] = await Promise.all([
      this.getPlayerHeroes(accountId),
      this.getHeroMetadata(),
    ]);

    // Transform raw data to domain types
    return rawHeroes.map((raw) => {
      const heroName = heroMetadata.get(raw.hero_id) || `Unknown Hero (${raw.hero_id})`;
      return this.transformHeroData(raw, heroName);
    });
  }
}

// Export singleton instance
export const openDotaService = new OpenDotaService();
