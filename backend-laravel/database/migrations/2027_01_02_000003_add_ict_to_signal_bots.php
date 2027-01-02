<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->jsonb('ict_settings')->nullable();
            $table->jsonb('ict_status')->nullable();
        });
    }

    public function down(): void
    {
        DB::table('signal_bots')->where('strategy', 'ict')->update(['enabled' => false, 'strategy' => 'ema']);
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->dropColumn(['ict_settings', 'ict_status']);
        });
    }
};
