/**
 * OpenDota API response type definitions
 */

/**
 * Raw response from GET /players/{account_id}/heroes
 */
export interface OpenDotaHeroResponse {
  hero_id: number;
  last_played: number; // Unix timestamp
  games: number;
  win: number;
  with_games: number;
  with_win: number;
  against_games: number;
  against_win: number;
}

/**
 * Hero metadata from GET /heroes
 */
export interface OpenDotaHeroMetadata {
  id: number;
  name: string; // Internal name (e.g., "npc_dota_hero_antimage")
  localized_name: string; // Display name (e.g., "Anti-Mage")
  primary_attr: string;
  attack_type: string;
  roles: string[];
}
