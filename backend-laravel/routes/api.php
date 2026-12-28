<?php

use App\Http\Controllers\ContactController;
use App\Http\Controllers\TimelineController;
use Illuminate\Support\Facades\Route;

/*
| Public API (/api/...). No login and no session.
| /api/chart/... is not here: Caddy sends it to backend-chart-api (FastAPI).
*/

Route::get('/timeline', [TimelineController::class, 'index']);
Route::post('/contact', ContactController::class)->middleware('throttle:5,1');
