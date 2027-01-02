<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->string('btc_profile', 12)->default('generic');
            $table->decimal('btc_spread', 12, 4)->nullable();
        });
    }

    public function down(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->dropColumn(['btc_profile', 'btc_spread']);
        });
    }
};
