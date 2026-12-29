<?php

use App\Http\Controllers\ContactController;
use App\Http\Controllers\ContentController;
use App\Http\Controllers\HomeController;
use App\Http\Controllers\MediaController;
use App\Http\Controllers\TimelineController;
use Illuminate\Support\Facades\Route;

/*
| Public API (/api/...). No login and no session.
| /api/chart/... is not here: Caddy sends it to backend-chart-api (FastAPI).
*/

Route::get('/home', [HomeController::class, 'show']);
Route::get('/timeline', [TimelineController::class, 'index']);
Route::post('/contact', ContactController::class)->middleware('throttle:5,1');

Route::get('/content', [ContentController::class, 'index']);
Route::get('/media/{id}', [MediaController::class, 'show'])->whereNumber('id');
