<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

/** One Telegram bot per market. The dashboard writes the settings, backend-chart-api/alert_bot.py reads them. */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('signal_bots', function (Blueprint $table) {
            $table->string('market', 16)->primary();
            $table->boolean('enabled')->default(false);
            $table->string('token')->nullable();
            $table->string('chat_id', 64)->nullable();
            $table->string('timeframe', 8)->default('1h');
            $table->string('language', 2)->default('km');
            $table->unsignedSmallInteger('daily_limit')->default(3);
            $table->boolean('send_exits')->default(true);
            $table->boolean('send_status')->default(false);
            $table->timestampTz('updated_at')->nullable(); // null = never saved
            // Written by the bot itself
            $table->timestampTz('last_checked_at')->nullable();
            $table->unsignedSmallInteger('sent_today')->default(0);
            $table->text('last_error')->nullable();
        });
        DB::table('signal_bots')->insert([['market' => 'BTCUSD'], ['market' => 'XAUUSD']]);
    }

    public function down(): void
    {
        Schema::dropIfExists('signal_bots');
    }
};
