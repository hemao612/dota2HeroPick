/**
 * Custom error classes for the application
 */

/**
 * Error thrown when Steam ID validation fails
 */
export class SteamIDError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'SteamIDError';
  }
}

/**
 * Error thrown for HTTP/network failures
 */
export class APIError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public response?: unknown
  ) {
    super(message);
    this.name = 'APIError';
  }
}

/**
 * Error thrown when rate limit is exceeded (429 responses)
 */
export class RateLimitError extends APIError {
  constructor(message: string = 'Rate limit exceeded') {
    super(message, 429);
    this.name = 'RateLimitError';
  }
}

/**
 * Error thrown when player is not found (404 responses)
 */
export class PlayerNotFoundError extends APIError {
  constructor(message: string = 'Player not found') {
    super(message, 404);
    this.name = 'PlayerNotFoundError';
  }
}
