<?php

namespace App\Http\Controllers\Admin;

use App\Enums\TimelineKind;
use App\Http\Controllers\Controller;
use App\Http\Requests\TimelineRequest;
use App\Services\Timelines;
use Illuminate\Http\JsonResponse;

class TimelineController extends Controller
{
    public function index(Timelines $timelines): JsonResponse
    {
        return response()->json($timelines->read(admin: true));
    }

    public function update(TimelineRequest $request, TimelineKind $kind, Timelines $timelines): JsonResponse
    {
        $entries = $timelines->save($kind, $request->entries(), $request->user()->id);

        return response()->json(['entries' => $entries]);
    }
}
