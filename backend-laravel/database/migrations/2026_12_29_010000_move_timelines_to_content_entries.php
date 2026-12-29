<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;
use Illuminate\Support\Str;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('content_entries', function (Blueprint $table) {
            $table->id();
            $table->string('kind', 50);
            $table->string('slug');
            $table->jsonb('data');
            $table->unsignedInteger('position')->default(0);
            $table->boolean('is_public')->default(false);
            $table->foreignId('updated_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestampsTz();
            $table->unique(['kind', 'slug']);
            $table->index(['kind', 'is_public', 'position', 'id']);
        });

        foreach (DB::table('timelines')->get() as $list) {
            $dates = ['created_at' => $list->created_at, 'updated_at' => $list->updated_at];
            // Remember even an explicitly empty list so Nuxt won't restore sample entries.
            DB::table('content_entries')->insert([
                ...$dates, 'kind' => 'timeline_list', 'slug' => $list->kind, 'data' => '{}',
            ]);
            $entries = json_decode($list->entries, true, flags: JSON_THROW_ON_ERROR);
            if (! is_array($entries) || ! array_is_list($entries)) {
                throw new RuntimeException('Invalid timeline list.');
            }
            foreach ($entries as $position => $data) {
                DB::table('content_entries')->insert([
                    ...$dates, 'kind' => $list->kind, 'slug' => (string) Str::uuid(),
                    'position' => $position, 'is_public' => true,
                    'data' => json_encode($data, JSON_THROW_ON_ERROR),
                ]);
            }
        }
        Schema::drop('timelines');
    }

    public function down(): void
    {
        $rows = DB::table('content_entries');
        if ((clone $rows)->whereNotIn('kind', ['experience', 'education', 'timeline_list'])->exists()
            || (clone $rows)->where('kind', '!=', 'timeline_list')->where('is_public', false)->exists()) {
            throw new RuntimeException('Rollback would lose content or publish hidden entries.');
        }

        $original = require __DIR__.'/2026_12_28_000000_create_timelines_table.php';
        $original->up();
        foreach ($rows->where('kind', 'timeline_list')->get() as $list) {
            $entries = DB::table('content_entries')->where('kind', $list->slug)
                ->orderBy('position')->orderBy('id')->pluck('data')
                ->map(fn ($json) => json_decode($json, flags: JSON_THROW_ON_ERROR));
            DB::table('timelines')->insert([
                'kind' => $list->slug, 'entries' => $entries->toJson(JSON_THROW_ON_ERROR),
                'created_at' => $list->created_at, 'updated_at' => $list->updated_at,
            ]);
        }
        Schema::drop('content_entries');
    }
};
