<?php

namespace App\Http\Controllers\Admin;

use App\Casts\Locked;
use App\Http\Controllers\Controller;
use App\Http\Requests\SignalBotRequest;
use App\Models\SignalBot;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;

/** The chart's Telegram bots. backend-chart-api/alert_bot.py reads these settings every minute. */
class SignalBotController extends Controller
{
    public function index(): JsonResponse
    {
        return response()->json(SignalBot::orderBy('market')->get()->map->forDashboard());
    }

    public function update(SignalBotRequest $request, SignalBot $bot): JsonResponse
    {
        abort_unless(Locked::ready(), 503, 'BOT_KEY is missing in .env. Run ./server.sh start: it makes one.');
        // touch() too: saving without a change still means "these are my settings"
        $bot->fill([...$request->settings(), 'last_error' => null])->touch();

        return response()->json($bot->forDashboard());
    }

    /** How the sent signals ended. Older signals have no saved result and are left out. */
    public function results(SignalBot $bot): JsonResponse
    {
        $signals = fn () => DB::table('chart.telegram_signals')->where('market', $bot->market);

        return response()->json([
            'totals' => $signals()->whereNotNull('result_r')->groupBy('strategy', 'timeframe')->orderBy('strategy')->orderBy('timeframe')
                ->selectRaw('strategy, timeframe, count(*) AS count, count(*) FILTER (WHERE result_r > 0) AS wins, sum(result_r) AS net, CASE WHEN count(risk_usd) = count(*) THEN sum(result_r * risk_usd)::float END AS usd')
                ->get(),
            'latest' => $signals()->where(fn ($query) => $query->where('open', true)->orWhereNotNull('result'))
                ->orderByDesc('sent_at')->limit(50)
                ->selectRaw('strategy, timeframe, side, extract(epoch FROM sent_at)::bigint AS time, open, result, result_r AS net, (result_r * risk_usd)::float AS usd')
                ->get(),
        ]);
    }

    public function resetCount(SignalBot $bot): JsonResponse
    {
        $bot->newQuery()->whereKey($bot->getKey())->toBase()->update([
            'count_reset_at' => DB::raw('CURRENT_TIMESTAMP'),
            'sent_today' => 0,
        ]);

        return response()->json($bot->refresh()->forDashboard());
    }

    /** Sends one message with the saved settings, so mistakes show up right away. */
    public function test(SignalBot $bot): JsonResponse
    {
        abort_unless($bot->token && $bot->chat_id, 422, 'Save the bot token and the chat first.');

        $name = ['BTCUSD' => 'BTC', 'XAUUSD' => 'GOLD'][$bot->market] ?? $bot->market;
        $text = $bot->language === 'km'
            ? "✅ សារសាកល្បង៖ សញ្ញា {$name} ({$bot->timeframe}) នឹងផ្ញើមកទីនេះ"
            : "✅ Test: {$name} signals ({$bot->timeframe}) will arrive here";

        try {
            $answer = Http::timeout(10)->asForm()
                ->post("https://api.telegram.org/bot{$bot->token}/sendMessage", [
                    'chat_id' => $bot->chat_id,
                    'text' => $text,
                    ...($bot->topic_id ? ['message_thread_id' => $bot->topic_id] : []),
                ]);
        } catch (ConnectionException) {
            // Its message contains the address, and the address contains the token
            abort(502, 'Telegram could not be reached. Try again in a minute.');
        }
        abort_unless($answer->json('ok') === true, 422, 'Telegram said: '.($answer->json('description') ?? 'error '.$answer->status()));

        return response()->json(['ok' => true]);
    }
}
