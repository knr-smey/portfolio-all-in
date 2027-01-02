<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Validation\Rule;
use Illuminate\Validation\Validator;

/** Same checks as app/utils/signalBot.ts, which checks the form before sending. */
class SignalBotRequest extends FormRequest
{
    public function rules(): array
    {
        return [
            'signalOnly' => ['sometimes', 'boolean:strict'],
            'enabled' => ['required', 'boolean:strict'],
            'token' => ['nullable', 'string', 'regex:/^\d{6,12}:[\w-]{30,60}$/D'], // empty = keep the saved one
            'chatId' => ['nullable', 'string', 'regex:/^(-?\d{4,20}|@\w{5,32})$/D'],
            // 1 is the General topic: Telegram only accepts that one without a number
            'topicId' => ['nullable', 'string', 'regex:/^([2-9]|[1-9]\d{1,8})$/D'],
            'strategy' => ['sometimes', Rule::in(['ema', 'fvg', 'both', 'ict'])],
            'btcProfile' => ['sometimes', Rule::in(['generic', 'standard', 'cent'])],
            'btcSpread' => ['nullable', 'numeric', 'decimal:0,4', 'gt:0', 'max:99999999'],
            'ict' => ['required_if:strategy,ict', 'array:mode,score,filters,exit'],
            'ict.exit' => ['sometimes', Rule::in(['fixed', 'structure', 'breakeven', 'partial', 'trailing', 'combined'])],
            'ict.mode' => ['required_with:ict', Rule::in(['paper', 'telegram'])],
            'ict.score' => ['required_with:ict', 'integer:strict', 'between:1,100'],
            'ict.filters' => ['present_with:ict', 'array', 'list', 'max:6'],
            'ict.filters.*' => ['distinct', Rule::in(['trend', 'sweep', 'block', 'gap', 'volume', 'adx'])],
            'timeframe' => ['required', Rule::in(['1m', '2m', '3m', '5m', '15m', '30m', '1h', '4h', '1d'])],
            'language' => ['required', Rule::in(['km', 'en'])],
            'accountBalance' => ['required_with:riskPercent', 'numeric', 'decimal:0,2', 'between:0.01,999999999999.99'],
            'riskPercent' => ['required_with:accountBalance', 'numeric', 'decimal:0,2', 'between:0.01,100'],
            'dailyLimit' => ['required', 'integer:strict', 'between:0,20'],
            'dailyLossLimit' => ['sometimes', 'nullable', 'numeric', 'decimal:0,2', 'between:0.5,50'],
            'sendExits' => ['required', 'boolean:strict'],
            'sendStatus' => ['required', 'boolean:strict'],
        ];
    }

    public function messages(): array
    {
        return [
            'token.regex' => 'This doesn’t look like a bot token. Copy it again from @BotFather.',
            'chatId.regex' => 'Use a number like -1001234567890, or a name like @mychannel.',
            'topicId.regex' => 'Use the topic’s number, like 42. For the General topic, leave this empty.',
            'dailyLimit.*' => 'Choose Unlimited or a number from 1 to 20.',
            'dailyLossLimit.*' => 'Choose 0.5 to 50, or leave it empty for no limit.',
        ];
    }

    public function after(): array
    {
        return [function (Validator $validator) {
            if ($this->input('strategy', $this->route('bot')->strategy) === 'ict') {
                if ($this->route('bot')->market !== 'BTCUSD' || ! in_array($this->input('timeframe'), ['5m', '15m'], true)) {
                    $validator->errors()->add('strategy', 'ICT requires BTCUSD on 5m or 15m.');
                }
                if ($this->input('ict.mode') === 'paper') {
                    return;
                }
            }
            if ($this->input('enabled') !== true) {
                return;
            }
            if (! $this->input('token') && ! $this->route('bot')->token) {
                $validator->errors()->add('token', 'Add the bot token before you turn this on.');
            }
            if (! $this->input('chatId')) {
                $validator->errors()->add('chatId', 'Add the chat before you turn this on.');
            }
        }];
    }

    public function settings(): array
    {
        $data = $this->validated();

        return [
            'enabled' => $data['enabled'],
            ...($this->route('bot')->market === 'BTCUSD' && isset($data['signalOnly'])
                ? ['signal_only' => $data['signalOnly']] : []),
            ...($this->route('bot')->market === 'BTCUSD' && isset($data['btcProfile']) ? [
                'btc_profile' => $data['btcProfile'],
                'btc_spread' => $data['btcProfile'] === 'generic' ? null : ($data['btcSpread'] ?? null),
            ] : []),
            'chat_id' => $data['chatId'] ?? null,
            'topic_id' => $data['topicId'] ?? null,
            ...(isset($data['strategy']) ? ['strategy' => $data['strategy']] : []),
            ...(($data['strategy'] ?? null) === 'ict' ? ['ict_settings' => $data['ict']] : []),
            'timeframe' => $data['timeframe'],
            'language' => $data['language'],
            ...(isset($data['accountBalance']) ? [
                'account_balance' => $data['accountBalance'],
                'risk_percent' => $data['riskPercent'],
            ] : []),
            'daily_limit' => $data['dailyLimit'],
            ...(array_key_exists('dailyLossLimit', $data) ? ['daily_loss_limit' => $data['dailyLossLimit']] : []),
            'send_exits' => $data['sendExits'],
            'send_status' => $data['sendStatus'],
            ...(filled($data['token'] ?? null) ? ['token' => $data['token']] : []),
        ];
    }
}
