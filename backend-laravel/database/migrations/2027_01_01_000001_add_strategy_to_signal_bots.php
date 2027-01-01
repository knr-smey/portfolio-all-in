<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->string('strategy', 8)->default('ema');
        });
    }

    public function down(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->dropColumn('strategy');
        });
    }
};
