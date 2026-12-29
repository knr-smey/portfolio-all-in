<?php

namespace App\Services;

use App\Models\ContentEntry;
use Illuminate\Support\Facades\DB;

class Catalog
{
    public const SLOTS = [
        'profile' => ['portrait', 'cv'],
        'site' => ['logo', 'favicon', 'touch-icon', 'social-card'],
        'page' => ['social-card'],
        'technology' => ['logo'],
        'skill_group' => [],
        'project' => ['cover', 'gallery', 'social-card'],
        'post' => ['cover', 'social-card'],
        'tool' => ['icon', 'social-card'],
    ];

    public const CREATABLE = ['project', 'post', 'skill_group', 'technology'];

    public static function url(object $asset, bool $admin = false): string
    {
        if ($asset->source !== 'upload') {
            return $asset->locator;
        }

        return ($admin ? '/api/admin/media/' : '/api/media/').$asset->id;
    }

    public function entries(bool $admin = false, ?string $kind = null): array
    {
        $rows = ContentEntry::whereIn('kind', array_keys(self::SLOTS))
            ->when($kind, fn ($q) => $q->where('kind', $kind))
            ->when(! $admin, fn ($q) => $q->where('is_public', true))
            ->orderBy('position')->orderBy('id')->get();
        $files = DB::table('entry_media as m')->join('media_assets as a', 'a.id', '=', 'm.asset_id')
            ->whereIn('entry_id', $rows->modelKeys())->orderBy('position')->get()->groupBy('entry_id');

        $result = [];
        foreach ($rows as $row) {
            $media = [];
            foreach ($files->get($row->id, []) as $file) {
                $media[] = [
                    'slot' => $file->slot, 'asset' => $file->id, 'url' => self::url($file, $admin),
                    'alt' => $file->alt ?? '', 'crop' => $file->crop,
                ];
            }
            $result[] = [
                'id' => $row->id, 'kind' => $row->kind, 'slug' => $row->slug, 'data' => $row->data,
                'media' => $media, 'position' => $row->position, 'isPublic' => $row->is_public,
            ];
        }

        return $result;
    }
}
