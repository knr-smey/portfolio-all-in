<?php

namespace App\Http\Controllers;

use App\Enums\TimelineKind;
use App\Models\Timeline;
use Illuminate\Http\JsonResponse;

class TimelineController extends Controller
{
    /** Experience and education for the home page. null = never saved: the site then shows app/data/about.ts. */
    public function index(): JsonResponse
    {
        $saved = Timeline::pluck('entries', 'kind');

        return response()->json([
            'experience' => $saved[TimelineKind::Experience->value] ?? null,
            'education' => $saved[TimelineKind::Education->value] ?? null,
        ]);
    }
}
