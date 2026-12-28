<?php

namespace Tests\Feature;

use App\Mail\ContactMessage;
use Illuminate\Support\Facades\Mail;
use RuntimeException;
use Tests\TestCase;

class ContactTest extends TestCase
{
    private array $form = ['name' => 'Dara', 'email' => 'dara@example.com', 'message' => 'Hello <b>there</b> & hi', 'company' => ''];

    protected function setUp(): void
    {
        parent::setUp();
        config(['portfolio.contact.to' => 'me@example.com', 'services.resend.key' => 'test']);
    }

    public function test_sends_the_message(): void
    {
        Mail::fake();
        $this->postJson('/api/contact', $this->form)->assertOk()->assertExactJson(['ok' => true]);

        Mail::assertSent(ContactMessage::class, function (ContactMessage $mail) {
            $mail->assertTo('me@example.com')
                ->assertFrom('onboarding@resend.dev', 'Portfolio')
                ->assertHasReplyTo('dara@example.com')
                ->assertHasSubject('New message from Dara')
                ->assertSeeInText('Hello <b>there</b> & hi', false);

            return true;
        });
    }

    public function test_checks_the_fields(): void
    {
        Mail::fake();
        $this->postJson('/api/contact', ['name' => ' ', 'email' => 'nope', 'message' => 'short'])
            ->assertStatus(422)
            ->assertJsonPath('errors.name.0', 'Please enter your name.')
            ->assertJsonPath('errors.email.0', 'This email doesn’t look right.')
            ->assertJsonPath('errors.message.0', 'Please write at least 10 characters.');
        Mail::assertNothingSent();
    }

    public function test_bots_think_it_worked(): void
    {
        Mail::fake();
        $this->postJson('/api/contact', ['company' => 'Spam Ltd'])->assertOk();
        Mail::assertNothingSent();
    }

    public function test_says_when_email_is_not_set_up(): void
    {
        config(['portfolio.contact.to' => null]);
        $this->postJson('/api/contact', $this->form)->assertStatus(503)
            ->assertJsonPath('message', 'The contact form is not set up yet. Please email me directly.');
    }

    public function test_hides_why_sending_failed(): void
    {
        Mail::shouldReceive('to->send')->andThrow(new RuntimeException('secret reason'));
        $this->postJson('/api/contact', $this->form)->assertStatus(502)->assertDontSee('secret reason');
    }

    public function test_stops_floods(): void
    {
        Mail::fake();
        foreach (range(1, 5) as $_) {
            $this->postJson('/api/contact', $this->form)->assertOk();
        }
        $this->postJson('/api/contact', $this->form)->assertStatus(429);
    }
}
