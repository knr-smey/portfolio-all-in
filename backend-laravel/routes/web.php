<?php

use App\Http\Controllers\Admin\AuthController;
use App\Http\Controllers\Admin\TimelineController;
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
        Route::put('/timeline/{kind}', [TimelineController::class, 'update']);
    });
});
