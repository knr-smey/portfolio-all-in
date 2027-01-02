<?php

use App\Http\Controllers\Admin\AuthController;
use App\Http\Controllers\Admin\PaperController;
use App\Http\Controllers\Admin\SignalBotController;
use App\Http\Controllers\Admin\TimelineController;
use App\Http\Controllers\ContentController;
use App\Http\Controllers\HomeController;
use App\Http\Controllers\MediaController;
use Illuminate\Support\Facades\Route;

/*
| Dashboard API (/api/admin/...). In web.php because the login needs a session cookie and CSRF protection.
| Put everything only you may do inside the `auth` group.
*/

Route::prefix('api/admin')->middleware('cache.headers:no_store')->group(function () {
    Route::get('/session', [AuthController::class, 'show']);
    Route::post('/login', [AuthController::class, 'login']);
    Route::post('/setup', [AuthController::class, 'setup']);

    Route::middleware('auth')->group(function () {
        Route::post('/logout', [AuthController::class, 'logout']);
        Route::get('/content', [ContentController::class, 'admin']);
        Route::put('/tools/{id}/visibility', [ContentController::class, 'toolVisibility'])->whereNumber('id');
        Route::post('/content', [ContentController::class, 'save']);
        Route::put('/content/{id}', [ContentController::class, 'save'])->whereNumber('id');
        Route::delete('/content/{id}', [ContentController::class, 'destroy'])->whereNumber('id');
        Route::get('/media', [MediaController::class, 'index']);
        Route::post('/media', [MediaController::class, 'store']);
        Route::get('/media/{id}', [MediaController::class, 'preview'])->whereNumber('id');
        Route::delete('/media/{id}', [MediaController::class, 'destroy'])->whereNumber('id');
        Route::put('/home', [HomeController::class, 'update']);
        Route::get('/timeline', [TimelineController::class, 'index']);
        Route::put('/timeline/{kind}', [TimelineController::class, 'update']);
        Route::get('/paper', [PaperController::class, 'index']);
        Route::post('/paper/reset', [PaperController::class, 'reset'])->middleware('throttle:5,1');
        Route::get('/signal-bots', [SignalBotController::class, 'index']);
        Route::put('/signal-bots/{bot}', [SignalBotController::class, 'update']);
        Route::get('/signal-bots/{bot}/results', [SignalBotController::class, 'results']);
        Route::post('/signal-bots/{bot}/reset-count', [SignalBotController::class, 'resetCount'])->middleware('throttle:10,1');
        Route::post('/signal-bots/{bot}/test', [SignalBotController::class, 'test'])->middleware('throttle:10,1');
    });
});
