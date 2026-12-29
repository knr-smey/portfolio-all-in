<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class TimelineTest extends TestCase
{
    use RefreshDatabase;

    private array $entry = ['period' => '2024 — Now', 'title' => 'Teacher', 'place' => 'Phnom Penh'];

    public function test_null_until_saved(): void
    {
        $this->getJson('/api/timeline')->assertOk()->assertExactJson(['experience' => null, 'education' => null]);
    }

    public function test_saving_needs_a_login(): void
    {
        $this->putJson('/api/admin/timeline/experience', ['entries' => [$this->entry]])->assertUnauthorized();
        $this->put('/api/admin/timeline/experience', ['entries' => [$this->entry]])->assertUnauthorized();
        $this->assertDatabaseMissing('content_entries', ['kind' => 'timeline_list']);
    }

    public function test_saves_clean_entries_in_order(): void
    {
        $sent = [
            [...$this->entry, 'title' => '  Second  ', 'description' => ' ', 'highlights' => ['One', ' ', 'Two'], 'extra' => 'x'],
            $this->entry,
        ];
        $clean = [[...$this->entry, 'title' => 'Second', 'highlights' => ['One', 'Two']], $this->entry];

        $this->actingAs(User::factory()->create());
        $this->putJson('/api/admin/timeline/experience', ['entries' => $sent])->assertOk()->assertJson(['entries' => $clean]);
        $this->getJson('/api/timeline')->assertExactJson(['experience' => $clean, 'education' => null]);

        // An emptied list stays empty: it doesn't go back to the starting text
        $this->putJson('/api/admin/timeline/experience', ['entries' => []])->assertOk();
        $this->getJson('/api/timeline')->assertExactJson(['experience' => [], 'education' => null]);
    }

    public function test_checks_the_fields(): void
    {
        $this->actingAs(User::factory()->create());
        $this->putJson('/api/admin/timeline/education', ['entries' => [$this->entry, ['title' => str_repeat('a', 201)]]])
            ->assertStatus(422)
            ->assertJson(['errors' => [
                'entries.1.period' => ['Please add the years.'],
                'entries.1.title' => ['Please keep it under 200 characters.'],
                'entries.1.place' => ['Please add the place.'],
            ]]);
        $this->putJson('/api/admin/timeline/education', ['entries' => 'x'])->assertStatus(422);
        $this->putJson('/api/admin/timeline/education', ['entries' => ['x']])->assertStatus(422);
        $this->putJson('/api/admin/timeline/hobbies', ['entries' => []])->assertNotFound();
    }

    public function test_hidden_entries_keep_identity_and_order_in_admin(): void
    {
        $this->getJson('/api/admin/timeline')->assertUnauthorized();
        $this->actingAs(User::factory()->create());
        $url = '/api/admin/timeline/education';
        $entries = $this->putJson($url, ['entries' => [
            $this->entry, [...$this->entry, 'title' => 'Private', 'isPublic' => false],
        ]])->assertOk()->json('entries');
        $this->getJson('/api/timeline')->assertExactJson(['experience' => null, 'education' => [$this->entry]]);
        $this->getJson('/api/admin/timeline')->assertJsonPath('education.1.isPublic', false);
        $id = DB::table('content_entries')->where('slug', $entries[1]['slug'])->value('id');
        $this->putJson($url, ['entries' => [$entries[1]]])->assertOk();

        $this->assertDatabaseHas('content_entries', ['id' => $id, 'position' => 0, 'is_public' => false]);
        $this->getJson('/api/timeline')->assertJsonPath('education', []);
        $this->putJson('/api/admin/timeline/experience', ['entries' => $entries])->assertUnprocessable();
        $this->assertDatabaseMissing('content_entries', ['kind' => 'experience']);
    }

    public function test_migration_round_trip_preserves_order_and_empty_lists(): void
    {
        $media = require database_path('migrations/2026_12_29_020000_create_content_media.php');
        $media->down();
        $migration = require database_path('migrations/2026_12_29_010000_move_timelines_to_content_entries.php');
        $migration->down();
        $entries = [$this->entry, [...$this->entry, 'title' => 'Second']];
        DB::table('timelines')->insert([
            ['kind' => 'experience', 'entries' => json_encode($entries)],
            ['kind' => 'education', 'entries' => '[]'],
        ]);
        $migration->up();
        $this->getJson('/api/timeline')->assertExactJson(['experience' => $entries, 'education' => []]);
        $migration->down();
        $this->assertSame($entries, json_decode(DB::table('timelines')->where('kind', 'experience')->value('entries'), true));
        $this->assertDatabaseHas('timelines', ['kind' => 'education', 'entries' => '[]']);
        $migration->up();
        $media->up();
    }
}
