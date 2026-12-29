<?php

namespace App\Http\Controllers;

use App\Services\Catalog;
use App\Services\Cloudinary;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Storage;
use Illuminate\Validation\ValidationException;

class MediaController extends Controller
{
    public function index()
    {
        $uses = DB::table('entry_media as m')->join('content_entries as e', 'e.id', '=', 'm.entry_id')
            ->select('kind', 'slug', 'asset_id', 'slot')->get()->groupBy('asset_id');

        return DB::table('media_assets')->orderByDesc('id')->get()->map(fn ($asset) => [
            'id' => $asset->id, 'name' => $asset->original_name ?: 'File '.$asset->id,
            'url' => Catalog::url($asset, true), 'pdf' => $asset->mime_type === 'application/pdf',
            'source' => $asset->source, 'uses' => $uses->get($asset->id, []),
        ]);
    }

    public function store(Request $request, Cloudinary $cloudinary)
    {
        if ($request->filled('url')) {
            $url = $request->validate(['url' => ['string', 'max:2048', 'not_regex:~[\s\x00-\x1f\x5c]~', 'regex:~^(?:/(?!/|api/)|https://[^/?#]+)~i']])['url'];
            $source = str_starts_with($url, '/') ? 'bundled' : 'external';
            $id = DB::table('media_assets')->where(['source' => $source, 'locator' => $url])->value('id')
                ?? DB::table('media_assets')->insertGetId([
                    'source' => $source, 'locator' => $url,
                    'original_name' => mb_substr(basename(parse_url($url, PHP_URL_PATH) ?? ''), 0, 255),
                    'uploaded_by' => $request->user()->id, 'created_at' => now(), 'updated_at' => now(),
                ]);

            return response()->json(['id' => $id], 201);
        }

        $request->validate(['file' => 'required|file|max:8192|mimetypes:image/jpeg,image/png,image/webp,application/pdf']);
        $file = $request->file('file');
        $type = $file->getMimeType();
        $size = null;
        if ($type !== 'application/pdf') {
            $size = @getimagesize($file->getRealPath());
            if (! $size || $size['mime'] !== $type || $size[0] * $size[1] > 25000000) {
                throw ValidationException::withMessages(['file' => 'Choose a valid image up to 25 megapixels.']);
            }
        }
        // Images go to Cloudinary when its keys are set. The CV always stays on this server.
        $source = $size && $cloudinary->enabled() ? 'cloudinary' : 'upload';
        $path = $source === 'cloudinary' ? $cloudinary->upload($file, $type) : $file->store('media', 'local');
        abort_unless($path, 500, 'Upload failed.');
        try {
            $id = DB::table('media_assets')->insertGetId([
                'source' => $source, 'locator' => $path, 'mime_type' => $type,
                'original_name' => mb_substr($file->getClientOriginalName(), 0, 255),
                'width' => $size[0] ?? null, 'height' => $size[1] ?? null,
                'bytes' => $file->getSize(), 'uploaded_by' => $request->user()->id,
                'created_at' => now(), 'updated_at' => now(),
            ]);
        } catch (\Throwable $error) {
            $source === 'cloudinary' ? rescue(fn () => $cloudinary->delete($path)) : Storage::disk('local')->delete($path);
            throw $error;
        }

        return response()->json(['id' => $id], 201);
    }

    public function show(int $id)
    {
        abort_unless(DB::table('entry_media')->join('content_entries', 'entry_id', '=', 'content_entries.id')
            ->where('asset_id', $id)->where('is_public', true)->exists(), 404);

        return $this->preview($id);
    }

    public function preview(int $id)
    {
        $asset = DB::table('media_assets')->where('source', 'upload')->find($id);
        abort_unless($asset && Storage::disk('local')->exists($asset->locator), 404);

        return Storage::disk('local')->response($asset->locator, null, [
            'Content-Type' => $asset->mime_type, 'X-Content-Type-Options' => 'nosniff',
            'Cache-Control' => 'private, no-store', 'Content-Security-Policy' => "default-src 'none'; sandbox",
        ], $asset->mime_type === 'application/pdf' ? 'attachment' : 'inline');
    }

    public function destroy(int $id, Cloudinary $cloudinary)
    {
        $asset = DB::transaction(function () use ($id, $cloudinary) {
            $asset = DB::table('media_assets')->lockForUpdate()->find($id);
            abort_unless($asset, 404);
            abort_if(DB::table('entry_media')->where('asset_id', $id)->exists(), 409, 'This file is still in use.');
            DB::table('media_assets')->where('id', $id)->delete();
            // If Cloudinary fails, this throws and the library entry stays, so you can try again
            if ($asset->source === 'cloudinary') {
                $cloudinary->delete($asset->locator);
            }

            return $asset;
        });
        if ($asset->source === 'upload') {
            Storage::disk('local')->delete($asset->locator);
        }

        return response()->noContent();
    }
}
