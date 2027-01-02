<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->timestampTz('paper_reset_at', 6)->nullable();
            $table->decimal('paper_initial', 14, 2)->nullable();
        });
    }

    public function down(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->dropColumn(['paper_reset_at', 'paper_initial']);
        });
    }
};
