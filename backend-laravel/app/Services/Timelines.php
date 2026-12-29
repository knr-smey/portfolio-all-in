<?php

namespace App\Services;

use App\Enums\TimelineKind;
use App\Models\ContentEntry;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;
use Illuminate\Validation\ValidationException;

class Timelines
{
    public function read(bool $admin = false): array
    {
        $kinds = array_column(TimelineKind::cases(), 'value');
        $rows = ContentEntry::whereIn('kind', [...$kinds, 'timeline_list'])
            ->orderBy('position')->orderBy('id')->get()->groupBy('kind');
        $result = array_fill_keys($kinds, null);
        foreach ($kinds as $kind) {
            if (! isset($rows[$kind]) && ! $rows->get('timeline_list')?->contains('slug', $kind)) {
                continue;
            }
            $result[$kind] = [];
            foreach ($rows->get($kind, []) as $row) {
                if ($admin || $row->is_public) {
                    $result[$kind][] = $admin
                        ? [...$row->data, 'slug' => $row->slug, 'isPublic' => $row->is_public]
                        : $row->data;
                }
            }
        }

        return $result;
    }

    public function save(TimelineKind $kind, array $entries, int $userId): array
    {
        return DB::transaction(function () use ($kind, $entries, $userId) {
            // Upserting the list row serializes concurrent replacements of the same list.
            ContentEntry::upsert([
                'kind' => 'timeline_list', 'slug' => $kind->value, 'data' => '{}', 'updated_by' => $userId,
            ], ['kind', 'slug'], ['updated_by', 'updated_at']);
            $existing = ContentEntry::where('kind', $kind->value)->get()->keyBy('slug');
            $saved = [];
            foreach ($entries as $position => $data) {
                $slug = $data['slug'] ?? null;
                $row = $slug ? $existing->pull($slug) : new ContentEntry;
                if (! $row) {
                    throw ValidationException::withMessages(["entries.$position.slug" => 'Entry changed. Reload before saving.']);
                }
                $row->kind = $kind->value;
                $row->slug = $slug ?? (string) Str::uuid();
                $row->position = $position;
                $row->is_public = $data['isPublic'] ?? true;
                $row->updated_by = $userId;
                unset($data['slug'], $data['isPublic']);
                $row->data = $data;
                $row->save();
                $saved[] = [...$data, 'slug' => $row->slug, 'isPublic' => $row->is_public];
            }
            ContentEntry::destroy($existing->modelKeys());

            return $saved;
        });
    }
}
