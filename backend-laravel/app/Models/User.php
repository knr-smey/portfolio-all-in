<?php

namespace App\Models;

use Database\Factories\UserFactory;
use Illuminate\Database\Eloquent\Attributes\Fillable;
use Illuminate\Database\Eloquent\Attributes\Hidden;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Foundation\Auth\User as Authenticatable;

/** The dashboard account. There is only one, and no sign-up. */
#[Fillable(['username', 'password'])]
#[Hidden(['password', 'remember_token'])]
class User extends Authenticatable
{
    /** @use HasFactory<UserFactory> */
    use HasFactory;

    /** Used by the browser setup and `php artisan admin:login`. Bcrypt reads at most 72 bytes. */
    public static function accountRules(): array
    {
        return [
            'username' => ['required', 'string', 'max:100'],
            'password' => ['required', 'string', 'min:12', 'max:72'],
        ];
    }

    public static function accountMessages(): array
    {
        return [
            'username.required' => 'Please choose a username.',
            'password.*' => 'Please use 12 to 72 characters for the password.',
        ];
    }

    protected function casts(): array
    {
        return ['password' => 'hashed'];
    }
}
