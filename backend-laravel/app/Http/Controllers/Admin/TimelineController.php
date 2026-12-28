<?php

namespace App\Http\Controllers\Admin;

use App\Enums\TimelineKind;
use App\Http\Controllers\Controller;
use App\Http\Requests\TimelineRequest;
use App\Models\Timeline;
use Illuminate\Http\JsonResponse;

class TimelineController extends Controller
{
    /** Saves the whole list, in the order it was sent. */
    public function update(TimelineRequest $request, TimelineKind $kind): JsonResponse
    {
        $timeline = Timeline::updateOrCreate(['kind' => $kind], ['entries' => $request->entries()]);

        return response()->json(['entries' => $timeline->entries]);
    }
}
