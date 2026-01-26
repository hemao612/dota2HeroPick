/**
 * Steam ID conversion utilities
 */

import { SteamID64, AccountID } from '../types/steam.types';
import { SteamIDError } from './errors';

// Magic number for SteamID64 to Account ID conversion
const STEAM_ID_BASE = BigInt('76561197960265728');

/**
 * Validates if a string is a valid SteamID64
 * SteamID64 must be a numeric string starting with 7656119
 */
export function validateSteamID64(id: string): boolean {
  // Check if it's a numeric string
  if (!/^\d+$/.test(id)) {
    return false;
  }

  // Check if it starts with 7656119 (all valid SteamID64s start with this)
  if (!id.startsWith('7656119')) {
    return false;
  }

  // Check length (SteamID64 is typically 17 digits)
  if (id.length !== 17) {
    return false;
  }

  return true;
}

/**
 * Converts SteamID64 to OpenDota Account ID
 * Algorithm: Account ID = SteamID64 - 76561197960265728
 *
 * @param id64 - SteamID64 string (e.g., "76561198047011640")
 * @returns Account ID number (e.g., 86745912)
 * @throws SteamIDError if the ID is invalid
 */
export function steamID64ToAccountID(id64: SteamID64): AccountID {
  if (!validateSteamID64(id64)) {
    throw new SteamIDError(`Invalid SteamID64 format: ${id64}`);
  }

  try {
    // Use BigInt for large number arithmetic
    const steamId = BigInt(id64);
    const accountId = steamId - STEAM_ID_BASE;

    // Convert back to number (Account ID should fit in a 32-bit integer)
    return Number(accountId);
  } catch (error) {
    throw new SteamIDError(`Failed to convert SteamID64: ${id64}`);
  }
}

/**
 * Converts OpenDota Account ID back to SteamID64
 * Algorithm: SteamID64 = Account ID + 76561197960265728
 *
 * @param accountId - Account ID number (e.g., 86745912)
 * @returns SteamID64 string (e.g., "76561198047011640")
 */
export function accountIDToSteamID64(accountId: AccountID): SteamID64 {
  const steamId = BigInt(accountId) + STEAM_ID_BASE;
  return steamId.toString();
}
