/**
 * Hero and player hero pool type definitions
 */

import { SteamID64, AccountID } from './steam.types';

/**
 * Hero statistics for a single hero
 */
export interface HeroStats {
  heroId: number;
  heroName: string;
  gamesPlayed: number;
  wins: number;
  winRate: number; // Percentage (0-100)
  lastPlayed: string; // ISO 8601 date string
}

/**
 * Complete hero pool for a single player
 */
export interface PlayerHeroPool {
  playerId: AccountID;
  steamId64: SteamID64;
  heroes: HeroStats[];
  totalGames: number;
  lastUpdated: string; // ISO 8601 date string
}

/**
 * Result from fetching a single player's hero pool
 * Used in API responses and UI
 */
export type HeroPoolFetchResult =
  | {
      success: true;
      steamId: SteamID64;
      data: PlayerHeroPool;
    }
  | {
      success: false;
      steamId: SteamID64;
      error: string;
    };
