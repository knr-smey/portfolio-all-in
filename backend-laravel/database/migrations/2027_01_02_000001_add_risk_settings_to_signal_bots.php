<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->decimal('account_balance', 14, 2)->default(10000);
            $table->decimal('risk_percent', 5, 2)->default(1);
        });
    }

    public function down(): void
    {
        Schema::table('signal_bots', function (Blueprint $table) {
            $table->dropColumn(['account_balance', 'risk_percent']);
        });
    }
};
