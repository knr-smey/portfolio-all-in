<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('media_assets', function (Blueprint $table) {
            $table->id();
            $table->string('source', 16);
            $table->text('locator');
            $table->unique(['source', 'locator']);
            $table->string('original_name')->nullable();
            $table->string('mime_type')->nullable();
            $table->unsignedBigInteger('bytes')->nullable();
            $table->unsignedInteger('width')->nullable();
            $table->unsignedInteger('height')->nullable();
            $table->foreignId('uploaded_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestampsTz();
        });
        Schema::create('entry_media', function (Blueprint $table) {
            $table->foreignId('entry_id')->constrained('content_entries')->cascadeOnDelete();
            $table->string('slot', 100);
            $table->unsignedInteger('position')->default(0);
            $table->foreignId('asset_id')->index()->constrained('media_assets')->restrictOnDelete();
            $table->text('alt')->nullable();
            $table->string('crop')->nullable();
            $table->primary(['entry_id', 'slot', 'position']);
        });

        $rows = json_decode(file_get_contents(database_path('seeders/content-v1.json')), true, flags: JSON_THROW_ON_ERROR);
        $legacy = DB::table('home_content')->where('id', 1)->value('content');
        $positions = [];
        foreach ($rows as $row) {
            $kind = $row['kind'];
            $position = $positions[$kind] ?? 0;
            $positions[$kind] = $position + 1;
            if ($kind === 'profile' && $legacy) {
                $home = json_decode($legacy, true, flags: JSON_THROW_ON_ERROR);
                $row['media']['portrait'] = [['url' => $home['photo'], 'alt' => $home['alt']]];
                unset($home['photo'], $home['alt']);
                $row['data'] = array_replace($row['data'], $home);
            }
            $id = DB::table('content_entries')->insertGetId([
                'kind' => $kind, 'slug' => $row['slug'], 'position' => $position,
                'is_public' => true, 'data' => json_encode($row['data'], JSON_THROW_ON_ERROR),
                'created_at' => now(), 'updated_at' => now(),
            ]);
            foreach ($row['media'] as $slot => $files) {
                foreach ($files as $index => $file) {
                    $url = $file['url'];
                    $asset = DB::table('media_assets')->where('locator', $url)->value('id')
                        ?? DB::table('media_assets')->insertGetId([
                            'source' => str_starts_with($url, '/') ? 'bundled' : 'external',
                            'locator' => $url, 'original_name' => substr(basename(parse_url($url, PHP_URL_PATH) ?? ''), 0, 255),
                            'created_at' => now(), 'updated_at' => now(),
                        ]);
                    DB::table('entry_media')->insert([
                        'entry_id' => $id, 'asset_id' => $asset, 'position' => $index,
                        'slot' => $slot, 'alt' => $file['alt'] ?? '', 'crop' => $file['crop'] ?? null,
                    ]);
                }
            }
        }
    }

    public function down(): void
    {
        $entries = DB::table('content_entries')->whereIn('kind', ['profile', 'site', 'page', 'tool', 'technology', 'skill_group', 'project', 'post']);
        if ((clone $entries)->whereNotNull('updated_by')->exists() || DB::table('media_assets')->whereIn('source', ['upload', 'cloudinary'])->exists()) {
            throw new RuntimeException('Export edited content and uploads before reverting this migration.');
        }
        Schema::drop('entry_media');
        Schema::drop('media_assets');
        $entries->delete();
    }
};
