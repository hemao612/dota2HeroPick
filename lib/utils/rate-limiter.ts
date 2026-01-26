/**
 * Token bucket rate limiter implementation
 *
 * OpenDota API limit: 60 requests per minute
 * This implementation uses a token bucket algorithm to ensure we don't exceed the limit.
 */

export class RateLimiter {
  private tokens: number;
  private lastRefill: number;
  private queue: Array<() => void> = [];

  /**
   * @param maxTokens - Maximum number of tokens (60 for OpenDota)
   * @param refillRate - Tokens per second (1 = 60 per minute)
   */
  constructor(
    private maxTokens: number = 60,
    private refillRate: number = 1
  ) {
    this.tokens = maxTokens;
    this.lastRefill = Date.now();
  }

  /**
   * Refill tokens based on elapsed time
   */
  private refill(): void {
    const now = Date.now();
    const elapsed = (now - this.lastRefill) / 1000; // seconds
    const tokensToAdd = elapsed * this.refillRate;

    this.tokens = Math.min(this.maxTokens, this.tokens + tokensToAdd);
    this.lastRefill = now;
  }

  /**
   * Wait for a token to become available
   * This method will resolve immediately if a token is available,
   * or wait until one becomes available
   */
  async waitForToken(): Promise<void> {
    return new Promise<void>((resolve) => {
      const attemptAcquire = () => {
        this.refill();

        if (this.tokens >= 1) {
          this.tokens -= 1;
          resolve();

          // Process next in queue if any
          if (this.queue.length > 0) {
            const next = this.queue.shift();
            if (next) {
              setTimeout(next, 0);
            }
          }
        } else {
          // Calculate wait time until next token
          const waitTime = ((1 - this.tokens) / this.refillRate) * 1000;
          setTimeout(attemptAcquire, Math.max(100, waitTime));
        }
      };

      // If no tokens available, add to queue
      if (this.tokens < 1) {
        this.queue.push(attemptAcquire);
      } else {
        attemptAcquire();
      }
    });
  }

  /**
   * Get current token count (for debugging)
   */
  getTokenCount(): number {
    this.refill();
    return this.tokens;
  }
}

// Export singleton instance
export const rateLimiter = new RateLimiter();
