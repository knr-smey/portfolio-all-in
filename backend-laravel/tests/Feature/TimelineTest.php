<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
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
        $this->assertDatabaseEmpty('timelines');
    }

    public function test_saves_clean_entries_in_order(): void
    {
        $sent = [
            [...$this->entry, 'title' => '  Second  ', 'description' => ' ', 'highlights' => ['One', ' ', 'Two'], 'extra' => 'x'],
            $this->entry,
        ];
        $clean = [[...$this->entry, 'title' => 'Second', 'highlights' => ['One', 'Two']], $this->entry];

        $this->actingAs(User::factory()->create());
        $this->putJson('/api/admin/timeline/experience', ['entries' => $sent])->assertOk()->assertExactJson(['entries' => $clean]);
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
}
