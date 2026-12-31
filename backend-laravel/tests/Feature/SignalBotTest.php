<?php

namespace Tests\Feature;

use App\Models\SignalBot;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class SignalBotTest extends TestCase
{
    use RefreshDatabase;

    private const TOKEN = '123456789:AAabcdefghijklmnopqrstuvwxyz0123456';

    private array $settings = [
        'enabled' => true, 'token' => self::TOKEN, 'chatId' => '-1001234567890', 'timeframe' => '4h',
        'language' => 'en', 'dailyLimit' => 5, 'sendExits' => true, 'sendStatus' => false,
    ];

    private function logIn(): void
    {
        $this->actingAs(User::factory()->create());
    }

    public function test_needs_a_login(): void
    {
        $this->getJson('/api/admin/signal-bots')->assertUnauthorized();
        $this->putJson('/api/admin/signal-bots/XAUUSD', $this->settings)->assertUnauthorized();
        $this->postJson('/api/admin/signal-bots/XAUUSD/test')->assertUnauthorized();
    }

    public function test_each_market_has_its_own_settings_and_the_token_stays_secret(): void
    {
        $this->logIn();
        $answer = $this->putJson('/api/admin/signal-bots/XAUUSD', $this->settings)->assertOk()
            ->assertJson(['market' => 'XAUUSD', 'enabled' => true, 'tokenEnd' => '3456', 'dailyLimit' => 5, 'timeframe' => '4h']);
        $list = $this->getJson('/api/admin/signal-bots')->assertOk()->assertJsonCount(2)
            ->assertJsonPath('0.market', 'BTCUSD')->assertJsonPath('0.enabled', false)->assertJsonPath('0.dailyLimit', 3)
            ->assertJsonPath('1.enabled', true);
        $this->assertStringNotContainsString(self::TOKEN, $answer->content().$list->content());
        $this->assertNull(SignalBot::find('BTCUSD')->updated_at);

        // An empty token keeps the saved one
        $this->putJson('/api/admin/signal-bots/XAUUSD', [...$this->settings, 'token' => '', 'dailyLimit' => 1])->assertOk();
        $this->assertSame(self::TOKEN, SignalBot::find('XAUUSD')->token);
        $this->assertSame(1, SignalBot::find('XAUUSD')->daily_limit);
    }

    public function test_checks_the_settings(): void
    {
        $this->logIn();
        $url = '/api/admin/signal-bots/BTCUSD';
        $this->putJson($url, [...$this->settings, 'token' => '', 'chatId' => ''])->assertStatus(422)->assertJsonValidationErrors(['token', 'chatId']);
        $this->putJson($url, [...$this->settings, 'enabled' => false, 'token' => '', 'chatId' => ''])->assertOk();
        foreach (['token' => 'abc', 'chatId' => 'my chat', 'topicId' => '1', 'timeframe' => '1m', 'language' => 'fr', 'dailyLimit' => 0] as $field => $wrong) {
            $this->putJson($url, [...$this->settings, $field => $wrong])->assertStatus(422)->assertJsonValidationErrors($field);
        }
        $this->putJson($url, [...$this->settings, 'dailyLimit' => 21])->assertStatus(422);
        $this->putJson('/api/admin/signal-bots/EURUSD', $this->settings)->assertNotFound();
    }

    public function test_sends_a_test_message(): void
    {
        $this->logIn();
        $url = '/api/admin/signal-bots/XAUUSD/test';
        Http::preventStrayRequests();
        $this->postJson($url)->assertStatus(422);

        $this->putJson('/api/admin/signal-bots/XAUUSD', $this->settings)->assertOk();
        Http::fake(['api.telegram.org/*' => Http::sequence()
            ->push(['ok' => true])
            ->push(['ok' => false, 'description' => 'Bad Request: chat not found'], 400)]);
        $this->postJson($url)->assertOk();
        Http::assertSent(fn ($request) => $request['chat_id'] === '-1001234567890' && str_contains($request['text'], 'GOLD'));
        $this->postJson($url)->assertStatus(422)->assertJson(['message' => 'Telegram said: Bad Request: chat not found']);
    }

    public function test_the_topic_is_optional(): void
    {
        $this->logIn();
        $url = '/api/admin/signal-bots/XAUUSD';
        Http::fake(['api.telegram.org/*' => Http::response(['ok' => true])]);

        $this->putJson($url, [...$this->settings, 'topicId' => '42'])->assertOk()->assertJson(['topicId' => '42']);
        $this->postJson("$url/test")->assertOk();
        Http::assertSent(fn ($request) => ($request['message_thread_id'] ?? null) === '42');

        $this->putJson($url, [...$this->settings, 'topicId' => ''])->assertOk()->assertJson(['topicId' => '']);
        $this->postJson("$url/test")->assertOk();
        Http::assertSent(fn ($request) => ! isset($request['message_thread_id']));
    }

    public function test_a_broken_connection_does_not_show_the_token(): void
    {
        $this->logIn();
        $this->putJson('/api/admin/signal-bots/XAUUSD', $this->settings)->assertOk();
        Http::fake(fn () => throw new ConnectionException('Failed: https://api.telegram.org/bot'.self::TOKEN));
        $answer = $this->postJson('/api/admin/signal-bots/XAUUSD/test')->assertStatus(502);
        $this->assertStringNotContainsString(self::TOKEN, $answer->content());
    }
}
