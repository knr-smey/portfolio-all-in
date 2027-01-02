<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            // In R (1R = the risk of one signal). Empty = no limit.
            $table->decimal('daily_loss_limit', 5, 2)->nullable()->default(3);
            $table->decimal('today_r', 10, 3)->default(0);
        });
    }

    public function down(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->dropColumn(['daily_loss_limit', 'today_r']);
        });
    }
};
