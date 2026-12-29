<?php

namespace App\Http\Controllers;

use App\Models\ContentEntry;
use App\Services\Catalog;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Arr;
use Illuminate\Support\Facades\DB;

class HomeController extends Controller
{
    public function show(Catalog $catalog): JsonResponse
    {
        $profile = $catalog->entries(false, 'profile')[0];
        $portrait = collect($profile['media'])->firstWhere('slot', 'portrait');
        $home = Arr::only($profile['data'], ['availability', 'headline', 'soft', 'intro', 'primary', 'primaryLink', 'secondary', 'secondaryLink', 'stats']);

        return response()->json(['home' => [...$home, 'photo' => $portrait['url'], 'alt' => $portrait['alt']]]);
    }

    public function update(Request $request): JsonResponse
    {
        $link = ['required', 'string', 'max:2048', 'not_regex:~[\s\x00-\x1f\x5c]~', 'regex:~^(?:/(?!/)|https://[^/?#]+)~i'];
        $home = $request->validate([
            'availability' => 'present|nullable|string|max:60',
            'headline' => 'required|string|max:120',
            'soft' => 'present|nullable|string|max:120',
            'intro' => 'required|string|max:600',
            'photo' => $link,
            'alt' => 'required|string|max:200',
            'primary' => 'required|string|max:50',
            'primaryLink' => $link,
            'secondary' => 'required|string|max:50',
            'secondaryLink' => $link,
            'stats' => 'required|array|list|size:3',
            'stats.*' => 'array:label,value',
            'stats.*.label' => 'required|string|max:60',
            'stats.*.value' => 'present|nullable|string|max:12',
        ]);
        $home['availability'] ??= '';
        $home['soft'] ??= '';

        DB::transaction(function () use ($home, $request) {
            $row = ContentEntry::where('kind', 'profile')->where('slug', 'main')->lockForUpdate()->firstOrFail();
            $row->data = array_replace($row->data, Arr::except($home, ['photo', 'alt']));
            $row->updated_by = $request->user()->id;
            $row->save();
            $url = $home['photo'];
            if (preg_match('~^/api/media/([0-9]+)$~D', $url, $match)) {
                $asset = DB::table('media_assets')->where('source', 'upload')->where('mime_type', 'like', 'image/%')->find($match[1]);
                abort_unless($asset, 422, 'Invalid portrait.');
                $id = $asset->id;
            } else {
                $id = DB::table('media_assets')->where('locator', $url)->value('id')
                    ?? DB::table('media_assets')->insertGetId([
                        'source' => str_starts_with($url, '/') ? 'bundled' : 'external',
                        'locator' => $url, 'created_at' => now(), 'updated_at' => now(),
                    ]);
            }
            DB::table('entry_media')->where('entry_id', $row->id)->where('slot', 'portrait')
                ->update(['asset_id' => $id, 'alt' => $home['alt']]);
        });

        return response()->json(['home' => $home]);
    }
}
