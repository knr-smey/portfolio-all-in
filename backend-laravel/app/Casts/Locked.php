<?php

namespace App\Casts;

use Illuminate\Contracts\Database\Eloquent\CastsAttributes;
use Illuminate\Database\Eloquent\Model;
use RuntimeException;

/**
 * Stores a value encrypted (AES-256-GCM). Opening it needs BOT_KEY from .env, which is never in the database.
 * Every value has its own random salt, so the same token looks different each time.
 * The bot opens them too: backend-chart-api/secret_box.py. Change both together.
 *
 * Stored text: "v1." + base64(salt 16 + nonce 12 + encrypted value + tag 16)
 */
class Locked implements CastsAttributes
{
    private const PREFIX = 'v1.';

    public static function ready(): bool
    {
        return strlen((string) config('services.signal_bots.key')) >= 32;
    }

    /** null = empty, or locked with another key */
    public function get(Model $model, string $key, mixed $value, array $attributes): ?string
    {
        if (! $value || ! self::ready() || ! str_starts_with($value, self::PREFIX)) {
            return null;
        }
        $bytes = base64_decode(substr($value, strlen(self::PREFIX)), true);
        if ($bytes === false || strlen($bytes) < 44) {
            return null;
        }
        [$salt, $nonce, $text, $tag] = [substr($bytes, 0, 16), substr($bytes, 16, 12), substr($bytes, 28, -16), substr($bytes, -16)];
        $plain = openssl_decrypt($text, 'aes-256-gcm', $this->key($salt), OPENSSL_RAW_DATA, $nonce, $tag, $this->place($model, $key));

        return $plain === false ? null : $plain;
    }

    public function set(Model $model, string $key, mixed $value, array $attributes): ?string
    {
        if (blank($value)) {
            return null;
        }
        if (! self::ready()) {
            throw new RuntimeException('BOT_KEY is missing in .env, or shorter than 32 characters.');
        }
        [$salt, $nonce, $tag] = [random_bytes(16), random_bytes(12), ''];
        $text = openssl_encrypt($value, 'aes-256-gcm', $this->key($salt), OPENSSL_RAW_DATA, $nonce, $tag, $this->place($model, $key));

        return self::PREFIX.base64_encode($salt.$nonce.$text.$tag);
    }

    private function key(string $salt): string
    {
        return hash_hkdf('sha256', config('services.signal_bots.key'), 32, 'signal-bots', $salt);
    }

    /** A value only opens in its own place: gold's token can't be moved to Bitcoin */
    private function place(Model $model, string $key): string
    {
        return $model->getKey().'.'.$key;
    }
}
