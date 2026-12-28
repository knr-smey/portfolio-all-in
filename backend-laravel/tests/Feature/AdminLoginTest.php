<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class AdminLoginTest extends TestCase
{
    use RefreshDatabase;

    private array $right = ['username' => 'smey', 'password' => 'correct horse battery'];

    public function test_login_and_logout(): void
    {
        User::factory()->create();
        $this->getJson('/api/admin/session')->assertExactJson(['loggedIn' => false, 'setup' => false]);
        $this->postJson('/api/admin/login', $this->right)->assertOk();
        $this->getJson('/api/admin/session')->assertExactJson(['loggedIn' => true, 'setup' => false])
            ->assertHeader('Cache-Control', 'no-store, private');
        $this->postJson('/api/admin/logout')->assertOk();
        $this->assertGuest();
    }

    public function test_wrong_name_and_wrong_password_get_the_same_answer(): void
    {
        User::factory()->create();
        foreach ([['username' => 'other'], ['password' => 'wrong password 1']] as $wrong) {
            $this->postJson('/api/admin/login', [...$this->right, ...$wrong])
                ->assertStatus(401)->assertJsonPath('message', 'Wrong username or password.');
        }
        $this->assertGuest();
    }

    public function test_five_wrong_tries_block_the_address(): void
    {
        User::factory()->create();
        foreach (range(1, 5) as $_) {
            $this->postJson('/api/admin/login', [...$this->right, 'password' => 'wrong'])->assertStatus(401);
        }
        $this->postJson('/api/admin/login', $this->right)->assertStatus(429)
            ->assertJsonPath('message', 'Too many tries. Please wait 15 min.');

        $this->withServerVariables(['REMOTE_ADDR' => '10.9.8.7'])->postJson('/api/admin/login', $this->right)->assertOk();
    }

    public function test_changing_the_password_logs_out_other_devices(): void
    {
        $user = User::factory()->create();
        $this->postJson('/api/admin/login', $this->right)->assertOk();
        $this->getJson('/api/admin/session')->assertJsonPath('loggedIn', true);

        $user->update(['password' => 'a different password']);
        $this->app['auth']->forgetGuards();
        $this->putJson('/api/admin/timeline/experience', ['entries' => []])->assertUnauthorized();
    }

    public function test_setup_only_once_and_only_on_your_own_computer(): void
    {
        $this->postJson('/api/admin/setup', $this->right)->assertForbidden(); // off by default (VPS)

        config(['portfolio.allow_setup' => true]);
        $this->postJson('http://raksmey.tech/api/admin/setup', $this->right)->assertForbidden();
        $this->postJson('http://localhost/api/admin/setup', [...$this->right, 'password' => 'short'])->assertStatus(422)
            ->assertJsonPath('message', 'Please use 12 to 72 characters for the password.');

        $this->getJson('http://localhost/api/admin/session')->assertExactJson(['loggedIn' => false, 'setup' => true]);
        $this->postJson('http://localhost/api/admin/setup', $this->right)->assertOk();
        $this->assertAuthenticated();
        $this->postJson('http://localhost/api/admin/setup', $this->right)->assertForbidden();
        $this->assertDatabaseCount('users', 1);
    }

    public function test_login_without_an_account_explains_what_to_do(): void
    {
        $this->postJson('/api/admin/login', $this->right)->assertStatus(503)
            ->assertJsonPath('message', 'No account yet. Run ./server.sh login on the server.');
    }

    public function test_command_creates_then_changes_the_one_account(): void
    {
        $run = fn (string $name, string $password, string $again) => $this->artisan('admin:login')
            ->expectsQuestion('Username', $name)
            ->expectsQuestion('Password (12 characters or more, typing is hidden)', $password)
            ->expectsQuestion('Same password again', $again);

        $run('smey', 'correct horse battery', 'correct horse battery')->assertSuccessful()->run();
        $run('raksmey', 'another long password', 'another long password')->assertSuccessful()->run();
        $run('x', 'another long password', 'something else')->assertFailed()->run();

        $this->assertDatabaseCount('users', 1);
        $this->postJson('/api/admin/login', ['username' => 'raksmey', 'password' => 'another long password'])->assertOk();
    }
}
