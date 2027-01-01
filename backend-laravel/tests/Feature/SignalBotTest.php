<?php

namespace Tests\Feature;

use App\Models\SignalBot;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Support\Facades\DB;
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

    public function test_strategies_are_saved_and_older_clients_keep_the_selection(): void
    {
        $this->logIn();
        $url = '/api/admin/signal-bots/BTCUSD';
        $this->putJson($url, $this->settings)->assertOk()->assertJsonPath('strategy', 'ema');
        foreach (['ema', 'fvg', 'both'] as $strategy) {
            $this->putJson($url, [...$this->settings, 'strategy' => $strategy])->assertOk()->assertJsonPath('strategy', $strategy);
        }
        $this->putJson($url, $this->settings)->assertOk()->assertJsonPath('strategy', 'both');
        $this->putJson($url, [...$this->settings, 'strategy' => 'invalid'])->assertJsonValidationErrors('strategy');
    }

    public function test_short_timeframes_are_saved(): void
    {
        $this->logIn();
        foreach (['1m', '2m', '3m'] as $timeframe) {
            $this->putJson('/api/admin/signal-bots/BTCUSD', [...$this->settings, 'timeframe' => $timeframe])
                ->assertOk()->assertJsonPath('timeframe', $timeframe);
            $this->assertSame($timeframe, SignalBot::find('BTCUSD')->timeframe);
        }
    }

    public function test_checks_the_settings(): void
    {
        $this->logIn();
        $url = '/api/admin/signal-bots/BTCUSD';
        $this->putJson($url, [...$this->settings, 'token' => '', 'chatId' => ''])->assertStatus(422)->assertJsonValidationErrors(['token', 'chatId']);
        $this->putJson($url, [...$this->settings, 'enabled' => false, 'token' => '', 'chatId' => ''])->assertOk();
        foreach (['token' => 'abc', 'chatId' => 'my chat', 'topicId' => '1', 'timeframe' => '4m', 'language' => 'fr', 'dailyLimit' => 0] as $field => $wrong) {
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

    public function test_the_token_and_chat_are_locked_in_the_database(): void
    {
        $this->logIn();
        $save = fn (string $market) => $this->putJson("/api/admin/signal-bots/$market", $this->settings)->assertOk();
        $row = fn (string $market) => DB::table('signal_bots')->where('market', $market)->first();
        $save('XAUUSD');
        $first = $row('XAUUSD');
        $this->assertStringStartsWith('v1.', $first->token);
        $this->assertStringStartsWith('v1.', $first->chat_id);
        $this->assertStringNotContainsString(self::TOKEN, json_encode($first));
        $this->assertStringNotContainsString('1001234567890', json_encode($first));
        $this->assertSame(self::TOKEN, SignalBot::find('XAUUSD')->token);

        // Another salt every time, and a value only opens in its own row
        $save('XAUUSD');
        $this->assertNotSame($first->token, $row('XAUUSD')->token);
        DB::table('signal_bots')->where('market', 'BTCUSD')->update(['token' => $first->token]);
        $this->assertNull(SignalBot::find('BTCUSD')->token);
    }

    public function test_another_key_cannot_open_it(): void
    {
        $this->logIn();
        $url = '/api/admin/signal-bots/XAUUSD';
        $this->putJson($url, $this->settings)->assertOk();
        config(['services.signal_bots.key' => str_repeat('other-key-', 4)]);
        $this->assertStringContainsString('BOT_KEY', $this->getJson('/api/admin/signal-bots')->assertOk()->json('1.error'));
        $this->putJson($url, [...$this->settings, 'token' => ''])->assertStatus(422)->assertJsonValidationErrors('token');
        $this->putJson($url, $this->settings)->assertOk()->assertJson(['error' => null, 'tokenEnd' => '3456']);

        config(['services.signal_bots.key' => '']);
        $this->putJson($url, $this->settings)->assertStatus(503);
    }

    public function test_opens_what_python_locked(): void
    {
        // The same text is in backend-chart-api/tests/test_signal_bots.py
        DB::table('signal_bots')->where('market', 'XAUUSD')->update(['token' => 'v1.sqmSejWGTIE9nafRZvVp3EI5Jd7+6qAEWrtB/CTxRzuYSWC5JVr8gSKsLrB4JgemcmNIKJmI']);
        $this->assertSame('123:python', SignalBot::find('XAUUSD')->token);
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
