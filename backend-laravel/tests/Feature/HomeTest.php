<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class HomeTest extends TestCase
{
    use RefreshDatabase;

    public function test_public_reads_and_authenticated_updates(): void
    {
        $this->getJson('/api/home')->assertJsonPath('home.photo', '/images/hero-photo-outline.webp');
        $this->putJson('/api/admin/home', [])->assertUnauthorized();
        $this->actingAs(User::factory()->create());

        $home = [
            'availability' => '', 'headline' => 'Designer', 'soft' => '',
            'intro' => 'Welcome', 'photo' => '/images/me.webp', 'alt' => 'Portrait',
            'primary' => 'Work', 'primaryLink' => '/#work',
            'secondary' => 'More', 'secondaryLink' => 'https://example.com',
            'stats' => [
                ['label' => 'Years', 'value' => '5+'],
                ['label' => 'Technologies', 'value' => null],
                ['label' => 'Tools', 'value' => '0'],
            ],
        ];
        $this->putJson('/api/admin/home', $home)->assertOk();
        $home['headline'] = 'Developer';
        $this->putJson('/api/admin/home', $home)->assertOk();
        $this->getJson('/api/home')->assertExactJson(['home' => $home]);
    }

    public function test_rejects_invalid_links_and_missing_statistics(): void
    {
        $this->actingAs(User::factory()->create());
        $this->putJson('/api/admin/home', [
            'primaryLink' => 'javascript:alert(1)',
            'secondaryLink' => '//example.com',
            'photo' => '/\\example.com',
            'stats' => [],
        ])->assertJsonValidationErrors(['primaryLink', 'secondaryLink', 'photo', 'stats']);
        $this->assertDatabaseEmpty('home_content');
    }
}
