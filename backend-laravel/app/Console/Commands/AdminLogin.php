<?php

namespace App\Console\Commands;

use App\Models\User;
use Illuminate\Console\Attributes\Description;
use Illuminate\Console\Attributes\Signature;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Validator;

#[Signature('admin:login')]
#[Description('Set or change the dashboard username and password (logs out every device)')]
class AdminLogin extends Command
{
    public function handle(): int
    {
        $data = [
            'username' => trim((string) $this->ask('Username', User::value('username'))),
            'password' => (string) $this->secret('Password (12 characters or more, typing is hidden)'),
        ];

        $validator = Validator::make($data, User::accountRules(), User::accountMessages());
        if ($validator->fails()) {
            $this->error($validator->errors()->first().' Nothing was changed.');

            return self::FAILURE;
        }
        if ($data['password'] !== (string) $this->secret('Same password again')) {
            $this->error('The two passwords are different. Nothing was changed.');

            return self::FAILURE;
        }

        User::firstOrNew()->fill($data)->save();
        DB::table('sessions')->delete();
        $this->info('Saved. Log in at /admin with your new password.');

        return self::SUCCESS;
    }
}
