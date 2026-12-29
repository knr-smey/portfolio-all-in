<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Storage;
use Tests\TestCase;

class CatalogTest extends TestCase
{
    use RefreshDatabase;

    public function test_all_seed_entries_can_be_saved_and_public_links_are_validated(): void
    {
        $this->getJson('/api/admin/content')->assertUnauthorized();
        $this->postJson('/api/admin/media')->assertUnauthorized();
        $this->actingAs(User::factory()->create());
        $rows = $this->getJson('/api/admin/content')->assertOk()->json('entries');
        $this->assertGreaterThan(30, count($rows));
        foreach ($rows as $row) {
            $this->putJson('/api/admin/content/'.$row['id'], $row)->assertOk();
        }
        $site = collect($rows)->firstWhere('kind', 'site');
        $site['data']['nav'][0]['to'] = 'javascript:alert(1)';
        $this->putJson('/api/admin/content/'.$site['id'], $site)->assertUnprocessable();
    }

    public function test_private_upload_and_usage_protection(): void
    {
        Storage::fake('local');
        $this->actingAs(User::factory()->create());
        $image = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=');
        $id = $this->post('/api/admin/media', ['file' => UploadedFile::fake()->createWithContent('test.png', $image)], ['Accept' => 'application/json'])->assertCreated()->json('id');
        $this->get('/api/media/'.$id)->assertNotFound();
        $this->get('/api/admin/media/'.$id)->assertOk();
        $row = ['slug' => 'new-tech', 'kind' => 'technology', 'position' => 1, 'isPublic' => false, 'data' => ['name' => 'New', 'icon' => null],
            'media' => [['asset' => $id, 'slot' => 'logo']]];
        $entry = $this->postJson('/api/admin/content', $row)->assertOk()->json('id');
        $this->get('/api/media/'.$id)->assertNotFound();
        $this->deleteJson('/api/admin/media/'.$id)->assertConflict();
        $row['isPublic'] = true;
        $this->putJson('/api/admin/content/'.$entry, $row)->assertOk();
        $this->get('/api/media/'.$id)->assertOk();
        $this->deleteJson('/api/admin/content/'.$entry)->assertNoContent();
        $this->deleteJson('/api/admin/media/'.$id)->assertNoContent();
        $this->get('/api/admin/media/'.$id)->assertNotFound();
    }

    public function test_images_go_to_cloudinary_and_the_cv_stays_here(): void
    {
        Storage::fake('local');
        config(['services.cloudinary' => ['cloud' => 'demo', 'key' => '123', 'secret' => 'shh', 'folder' => 'portfolio-local']]);
        $destroy = ['error' => ['message' => 'down']];
        $status = 500;
        Http::preventStrayRequests();
        Http::fake([
            '*/demo/image/upload' => Http::response(['public_id' => 'portfolio-local/abc', 'version' => 7, 'format' => 'png']),
            '*/demo/image/destroy' => function () use (&$destroy, &$status) {
                return Http::response($destroy, $status);
            },
        ]);
        $this->actingAs(User::factory()->create());
        $send = fn (string $name, string $content) => $this->post('/api/admin/media',
            ['file' => UploadedFile::fake()->createWithContent($name, $content)], ['Accept' => 'application/json']);

        $image = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=');
        $id = $send('test.png', $image)->assertCreated()->json('id');
        $url = 'https://res.cloudinary.com/demo/image/upload/f_auto,q_auto,c_limit,w_2000/v7/portfolio-local/abc.png';
        $this->assertDatabaseHas('media_assets', ['id' => $id, 'source' => 'cloudinary', 'locator' => $url]);
        $this->assertSame($url, collect($this->getJson('/api/admin/media')->json())->firstWhere('id', $id)['url']);
        $this->assertSame([], Storage::disk('local')->allFiles());

        $cv = $send('cv.pdf', "%PDF-1.4\n%%EOF")->assertCreated()->json('id');
        $this->assertDatabaseHas('media_assets', ['id' => $cv, 'source' => 'upload']);
        Http::assertSentCount(1);

        // A failed delete keeps the entry; the next try removes it
        $this->deleteJson('/api/admin/media/'.$id)->assertUnprocessable();
        $this->assertDatabaseHas('media_assets', ['id' => $id]);
        [$destroy, $status] = [['result' => 'ok'], 200];
        $this->deleteJson('/api/admin/media/'.$id)->assertNoContent();
        $this->assertDatabaseMissing('media_assets', ['id' => $id]);
        Http::assertSent(fn ($request) => str_ends_with($request->url(), '/destroy') && $request['public_id'] === 'portfolio-local/abc'
            && $request['signature'] === sha1("invalidate=true&public_id=portfolio-local/abc&timestamp={$request['timestamp']}shh"));
    }

    public function test_legacy_profile_overrides_defaults_and_invalid_replacement_is_atomic(): void
    {
        $migration = require database_path('migrations/2026_12_29_020000_create_content_media.php');
        $migration->down();
        $saved = ['headline' => 'My saved headline', 'availability' => '', 'photo' => 'https://example.org/me.jpg', 'alt' => 'My portrait'];
        DB::table('home_content')->insert(['id' => 1, 'content' => json_encode($saved)]);
        $migration->up();
        $this->getJson('/api/home')->assertJson(['home' => $saved]);
        $this->actingAs(User::factory()->create());
        $entry = collect($this->getJson('/api/admin/content')->json('entries'))->firstWhere('kind', 'profile');
        $entry['data']['headline'] = 'Invalid change';
        $entry['media'] = [];
        $this->putJson('/api/admin/content/'.$entry['id'], $entry)->assertUnprocessable();
        $this->getJson('/api/home')->assertJson(['home' => $saved]);
    }

    public function test_rejects_unsafe_file_links_and_unsupported_uploads(): void
    {
        $this->actingAs(User::factory()->create());
        foreach (['//example.org/path', '/api/admin/session', 'javascript:alert(1)'] as $url) {
            $this->postJson('/api/admin/media', compact('url'))->assertUnprocessable();
        }
        $this->postJson('/api/admin/media', ['url' => 'https://example.org/image.png'])->assertCreated();
        $this->post('/api/admin/media', ['file' => UploadedFile::fake()->createWithContent('image.svg', '<svg></svg>')], ['Accept' => 'application/json'])->assertUnprocessable();
    }
}
