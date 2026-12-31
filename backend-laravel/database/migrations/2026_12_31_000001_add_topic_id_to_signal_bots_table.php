<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/** Optional: the topic of a Telegram group that the bot posts in. */
return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', fn (Blueprint $table) => $table->string('topic_id', 16)->nullable());
    }

    public function down(): void
    {
        Schema::table('signal_bots', fn (Blueprint $table) => $table->dropColumn('topic_id'));
    }
};
