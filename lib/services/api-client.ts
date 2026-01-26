/**
 * HTTP client with retry logic and error handling
 */

import axios, { AxiosInstance, AxiosError, AxiosRequestConfig } from 'axios';
import { APIError, RateLimitError, PlayerNotFoundError } from '../utils/errors';

/**
 * Creates an Axios instance with retry logic
 */
export function createAPIClient(baseURL: string): AxiosInstance {
  const client = axios.create({
    baseURL,
    timeout: 10000, // 10 seconds
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Request interceptor for logging
  client.interceptors.request.use(
    (config) => {
      console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
      return config;
    },
    (error) => {
      return Promise.reject(error);
    }
  );

  // Response interceptor for error handling
  client.interceptors.response.use(
    (response) => {
      return response;
    },
    async (error: AxiosError) => {
      // Normalize errors
      if (error.response) {
        const status = error.response.status;

        if (status === 404) {
          throw new PlayerNotFoundError('Player not found or profile is private');
        }

        if (status === 429) {
          throw new RateLimitError('Rate limit exceeded, please try again later');
        }

        throw new APIError(
          `HTTP ${status}: ${error.message}`,
          status,
          error.response.data
        );
      }

      if (error.request) {
        throw new APIError('Network error: No response received from server');
      }

      throw new APIError(`Request failed: ${error.message}`);
    }
  );

  return client;
}

/**
 * Retry configuration
 */
interface RetryConfig {
  maxRetries: number;
  baseDelay: number; // milliseconds
}

/**
 * Execute a request with exponential backoff retry logic
 *
 * @param fn - Async function to execute
 * @param config - Retry configuration
 * @returns Result of the function
 */
export async function withRetry<T>(
  fn: () => Promise<T>,
  config: RetryConfig = { maxRetries: 3, baseDelay: 1000 }
): Promise<T> {
  let lastError: Error | undefined;

  for (let attempt = 0; attempt < config.maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      lastError = error as Error;

      // Don't retry on certain errors
      if (
        error instanceof PlayerNotFoundError ||
        error instanceof RateLimitError
      ) {
        throw error;
      }

      // Calculate exponential backoff delay
      const delay = config.baseDelay * Math.pow(2, attempt);

      console.log(
        `[API] Retry attempt ${attempt + 1}/${config.maxRetries} after ${delay}ms`
      );

      // Wait before retrying
      await new Promise((resolve) => setTimeout(resolve, delay));
    }
  }

  // All retries failed
  throw lastError || new APIError('Request failed after all retries');
}
