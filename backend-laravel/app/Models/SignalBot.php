<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/** Settings of the Telegram bot of one market (BTCUSD, XAUUSD). */
class SignalBot extends Model
{
    public const CREATED_AT = null;

    public $incrementing = false;

    protected $primaryKey = 'market';

    protected $keyType = 'string';

    protected $fillable = ['enabled', 'token', 'chat_id', 'topic_id', 'timeframe', 'language', 'daily_limit', 'send_exits', 'send_status', 'last_error'];

    protected function casts(): array
    {
        return [
            'enabled' => 'boolean',
            'send_exits' => 'boolean',
            'send_status' => 'boolean',
            'last_checked_at' => 'datetime',
        ];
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
            'timeframe' => $this->timeframe,
            'language' => $this->language,
            'dailyLimit' => $this->daily_limit,
            'sendExits' => $this->send_exits,
            'sendStatus' => $this->send_status,
            'sentToday' => $this->sent_today,
            // The bot looks every minute
            'running' => (bool) $this->last_checked_at?->isAfter(now()->subMinutes(5)),
            'error' => $this->last_error,
        ];
    }
}
