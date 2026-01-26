/**
 * API Route: POST /api/hero-pools
 * Fetches hero pools for 5 players given their Steam IDs
 */

import { NextRequest, NextResponse } from 'next/server';
import { z } from 'zod';
import { heroPoolFetcher } from '@/lib/core/hero-pool-fetcher';
import { SteamIDError } from '@/lib/utils/errors';

// Request body validation schema
const RequestSchema = z.object({
  steamIds: z
    .array(z.string())
    .length(5, 'Must provide exactly 5 Steam IDs')
    .refine(
      (ids) => ids.every((id) => id.trim().length > 0),
      'Steam IDs cannot be empty'
    ),
});

export async function POST(request: NextRequest) {
  try {
    // Parse request body
    const body = await request.json();

    // Validate request body
    const validation = RequestSchema.safeParse(body);
    if (!validation.success) {
      return NextResponse.json(
        {
          success: false,
          error: validation.error.errors[0]?.message || 'Invalid request format',
        },
        { status: 400 }
      );
    }

    const { steamIds } = validation.data;

    // Fetch hero pools
    const results = await heroPoolFetcher.fetchHeroPools(steamIds);

    // Return results (both successes and failures)
    return NextResponse.json({
      success: true,
      data: results,
    });
  } catch (error) {
    console.error('[API Error]', error);

    // Handle specific errors
    if (error instanceof SteamIDError) {
      return NextResponse.json(
        {
          success: false,
          error: error.message,
        },
        { status: 400 }
      );
    }

    if (error instanceof z.ZodError) {
      return NextResponse.json(
        {
          success: false,
          error: 'Invalid request: must provide exactly 5 Steam IDs',
        },
        { status: 400 }
      );
    }

    // Generic error
    return NextResponse.json(
      {
        success: false,
        error: 'Internal server error',
      },
      { status: 500 }
    );
  }
}

// Disable caching for this API route
export const dynamic = 'force-dynamic';
