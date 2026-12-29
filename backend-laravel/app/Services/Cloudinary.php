<?php

namespace App\Services;

use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Str;
use Illuminate\Validation\ValidationException;

/** Stores dashboard images on cloudinary.com. Without keys in .env, uploads stay on this server. */
class Cloudinary
{
    public function enabled(): bool
    {
        return filled(config('services.cloudinary.cloud'))
            && filled(config('services.cloudinary.key'))
            && filled(config('services.cloudinary.secret'));
    }

    /** Returns the public link: the best format for each browser, compressed, at most 2000px wide. */
    public function upload(UploadedFile $file, string $mime): string
    {
        $stream = fopen($file->getRealPath(), 'r');
        $image = $this->call('upload', [
            'folder' => config('services.cloudinary.folder'), 'public_id' => (string) Str::uuid(),
        ], $stream, Str::after($mime, '/'));
        if (! isset($image['public_id'], $image['version'], $image['format'])) {
            $this->fail('Unexpected upload answer');
        }

        return 'https://res.cloudinary.com/'.config('services.cloudinary.cloud')
            ."/image/upload/f_auto,q_auto,c_limit,w_2000/v{$image['version']}/{$image['public_id']}.{$image['format']}";
    }

    public function delete(string $url): void
    {
        // The id is everything between the version and the file extension
        if (! preg_match('~/v\d+/(.+)\.\w+$~D', $url, $match)) {
            $this->fail('No image id in '.$url);
        }
        $result = $this->call('destroy', ['public_id' => $match[1], 'invalidate' => 'true'])['result'] ?? null;
        if (! in_array($result, ['ok', 'not found'], true)) {
            $this->fail('Unexpected delete answer');
        }
    }

    /** @param resource|null $stream */
    private function call(string $action, array $params, $stream = null, string $extension = ''): array
    {
        $params['timestamp'] = (string) time();
        ksort($params);
        $text = implode('&', array_map(fn ($key) => $key.'='.$params[$key], array_keys($params)));
        $params['signature'] = sha1($text.config('services.cloudinary.secret'));
        $params['api_key'] = config('services.cloudinary.key');

        $request = Http::connectTimeout(5)->timeout(40);
        $request = $stream ? $request->attach('file', $stream, 'image.'.$extension) : $request->asForm();
        try {
            $response = $request->post('https://api.cloudinary.com/v1_1/'.config('services.cloudinary.cloud').'/image/'.$action, $params);
        } catch (ConnectionException $error) {
            $this->fail($error->getMessage());
        }
        if (! $response->successful()) {
            $this->fail($response->status().' '.$response->json('error.message'));
        }

        return $response->json() ?? [];
    }

    private function fail(string $reason): never
    {
        Log::error('Cloudinary: '.$reason);
        throw ValidationException::withMessages(['file' => 'Cloudinary did not answer as expected. Nothing was changed. Please try again.']);
    }
}
