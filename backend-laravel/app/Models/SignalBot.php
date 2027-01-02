<?php

namespace App\Models;

use App\Casts\Locked;
use Illuminate\Database\Eloquent\Model;

/** Settings of the Telegram bot of one market (BTCUSD, XAUUSD). */
class SignalBot extends Model
{
    public const CREATED_AT = null;

    public $incrementing = false;

    protected $primaryKey = 'market';

    protected $keyType = 'string';

    protected $fillable = ['enabled', 'signal_only', 'token', 'chat_id', 'topic_id', 'strategy', 'btc_profile', 'btc_spread', 'ict_settings', 'timeframe', 'language', 'daily_limit', 'daily_loss_limit', 'account_balance', 'risk_percent', 'send_exits', 'send_status', 'last_error'];

    protected function casts(): array
    {
        return [
            'token' => Locked::class,
            'chat_id' => Locked::class,
            'enabled' => 'boolean',
            'signal_only' => 'boolean',
            'ict_settings' => 'array',
            'ict_status' => 'array',
            'send_exits' => 'boolean',
            'send_status' => 'boolean',
            'last_checked_at' => 'datetime',
        ];
    }

    /** Something is saved, but it was locked with another key */
    private function cannotOpen(): bool
    {
        return ($this->getRawOriginal('token') && ! $this->token) || ($this->getRawOriginal('chat_id') && ! $this->chat_id);
    }

    /** What the dashboard may see. The token never leaves the server, only its last 4 characters. */
    public function forDashboard(): array
    {
        return [
            'market' => $this->market,
            'enabled' => $this->enabled,
            'tokenEnd' => $this->token ? substr($this->token, -4) : null,
            'chatId' => $this->chat_id ?? '',
            'topicId' => $this->topic_id ?? '',
            'strategy' => $this->strategy,
            'btcProfile' => $this->btc_profile,
            'btcSpread' => $this->btc_spread === null ? null : (float) $this->btc_spread,
            'ict' => $this->ict_settings,
            'ictStatus' => $this->ict_status,
            'timeframe' => $this->timeframe,
            'language' => $this->language,
            'accountBalance' => (float) $this->account_balance,
            'riskPercent' => (float) $this->risk_percent,
            'signalOnly' => (bool) $this->signal_only,
            'dailyLimit' => $this->daily_limit,
            'dailyLossLimit' => $this->daily_loss_limit === null ? null : (float) $this->daily_loss_limit,
            'todayR' => (float) $this->today_r,
            'sendExits' => $this->send_exits,
            'sendStatus' => $this->send_status,
            'sentToday' => $this->sent_today,
            // The bot looks every minute
            'running' => (bool) $this->last_checked_at?->isAfter(now()->subMinutes(5)),
            'error' => $this->cannotOpen() ? 'BOT_KEY in .env has changed. Enter the bot token and the chat again.' : $this->last_error,
        ];
    }
}
