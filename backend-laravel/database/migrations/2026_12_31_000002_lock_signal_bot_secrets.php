<?php

use App\Models\SignalBot;
use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

/** The token and chat ID are stored encrypted (app/Casts/Locked.php). That text is longer. */
return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->text('token')->nullable()->change();
            $table->text('chat_id')->nullable()->change();
        });
        // Lock what was saved as plain text before
        foreach (DB::table('signal_bots')->get() as $row) {
            $plain = array_filter(['token' => $row->token, 'chat_id' => $row->chat_id]);
            if ($plain) {
                SignalBot::withoutTimestamps(fn () => SignalBot::find($row->market)->forceFill($plain)->save());
            }
        }
    }

    public function down(): void
    {
        // The locked text doesn't fit in the old columns, so the text columns stay
    }
};
