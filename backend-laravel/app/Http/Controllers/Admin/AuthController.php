<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\User;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\RateLimiter;

class AuthController extends Controller
{
    private const MAX_TRIES = 5;

    private const TRY_WINDOW = 15 * 60;

    /** Tells the dashboard what to show: the editor, the login form or "create your account". */
    public function show(Request $request): JsonResponse
    {
        return response()->json([
            'loggedIn' => Auth::check(),
            'setup' => $this->canCreateAccount($request),
        ]);
    }

    public function login(Request $request): JsonResponse
    {
        $credentials = $request->validate([
            'username' => ['required', 'string', 'max:100'],
            'password' => ['required', 'string', 'max:500'],
        ]);

        abort_unless(User::exists(), 503, 'No account yet. Run ./server.sh login on the server.');

        $key = 'login:'.$request->ip();
        if (RateLimiter::tooManyAttempts($key, self::MAX_TRIES)) {
            $minutes = (int) ceil(RateLimiter::availableIn($key) / 60);
            abort(429, "Too many tries. Please wait {$minutes} min.");
        }
        RateLimiter::hit($key, self::TRY_WINDOW);

        // The same answer for a wrong name and a wrong password
        abort_unless(Auth::attempt($credentials), 401, 'Wrong username or password.');

        RateLimiter::clear($key);
        $request->session()->regenerate();

        return response()->json(['ok' => true]);
    }

    /** First visit only, on your own computer: creates the one dashboard account. */
    public function setup(Request $request): JsonResponse
    {
        abort_unless($this->canCreateAccount($request), 403, 'An account cannot be created here.');

        $data = $request->validate(User::accountRules(), User::accountMessages());

        // One at a time, so two requests at once can't both create the account
        $user = Cache::lock('admin-setup', 10)->block(5, function () use ($request, $data) {
            abort_unless($this->canCreateAccount($request), 403, 'An account cannot be created here.');

            return User::create($data);
        });

        Auth::login($user);
        $request->session()->regenerate();

        return response()->json(['ok' => true]);
    }

    public function logout(Request $request): JsonResponse
    {
        Auth::logout();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return response()->json(['ok' => true]);
    }

    private function canCreateAccount(Request $request): bool
    {
        return config('portfolio.allow_setup')
            && in_array($request->getHost(), ['localhost', '127.0.0.1'], true)
            && User::doesntExist();
    }
}
