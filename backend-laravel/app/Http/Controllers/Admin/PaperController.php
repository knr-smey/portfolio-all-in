<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\SignalBot;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\DB;

class PaperController extends Controller
{
    private function trades()
    {
        return DB::table('chart.ict_signals')->where('market', 'BTCUSD')->where('mode', 'paper');
    }

    public function index(): JsonResponse
    {
        $bot = SignalBot::findOrFail('BTCUSD');
        $query = $this->trades()->orderBy('sent_at');
        if ($bot->paper_reset_at) {
            $query->where('sent_at', '>=', $bot->paper_reset_at);
        }
        $history = [];
        $initial = $bot->paper_initial;
        foreach ($query->get(['entry_time', 'timeframe', 'plan', 'result', 'pnl']) as $row) {
            $plan = json_decode($row->plan, true, flags: JSON_THROW_ON_ERROR);
            $initial ??= $plan['balance'] ?? $bot->account_balance;
            $history[] = [
                'time' => $row->entry_time + (int) $row->timeframe * 60,
                'tf' => $row->timeframe,
                'plan' => $plan,
                'result' => $row->result,
                'pnl' => $row->pnl === null ? null : (float) $row->pnl,
            ];
        }

        return response()->json([
            'initial' => (float) ($initial ?? $bot->account_balance),
            'budgetBalance' => (float) $bot->account_balance,
            'active' => $bot->enabled && $bot->strategy === 'ict' && ($bot->ict_settings['mode'] ?? '') === 'paper',
            'running' => $bot->forDashboard()['running'],
            'error' => $bot->last_error,
            'history' => $history,
        ]);
    }

    public function reset(): JsonResponse
    {
        // Keep all records. A new session begins at the saved USD balance.
        DB::transaction(function () {
            $bot = SignalBot::lockForUpdate()->findOrFail('BTCUSD');
            abort_if($this->trades()->whereNull('result')->exists(), 409, 'Wait for the open paper trade to close.');
            $bot->paper_reset_at = DB::raw('CURRENT_TIMESTAMP');
            $bot->paper_initial = $bot->account_balance;
            if (($bot->ict_settings['mode'] ?? '') === 'paper') {
                $bot->ict_status = null;
            }
            $bot->save();
        });

        return $this->index();
    }
}
