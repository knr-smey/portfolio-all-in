<?php

namespace App\Http\Controllers;

use App\Services\Timelines;
use Illuminate\Http\JsonResponse;

class TimelineController extends Controller
{
    /** Experience and education for the home page. null = never saved: the site then shows app/data/about.ts. */
    public function index(Timelines $timelines): JsonResponse
    {
        return response()->json($timelines->read());
    }
}
