<?php

namespace App\Mail;

use Illuminate\Mail\Mailable;
use Illuminate\Mail\Mailables\Address;
use Illuminate\Mail\Mailables\Content;
use Illuminate\Mail\Mailables\Envelope;
use Symfony\Component\Mime\Address as MimeAddress;

class ContactMessage extends Mailable
{
    public function __construct(
        public string $name,
        public string $email,
        public string $message,
    ) {}

    public function envelope(): Envelope
    {
        $from = MimeAddress::create(config('portfolio.contact.from'));

        return new Envelope(
            from: new Address($from->getAddress(), $from->getName()),
            replyTo: [new Address($this->email)],
            subject: "New message from {$this->name}",
        );
    }

    public function content(): Content
    {
        // Not "message": mail views already use that name
        return new Content(text: 'mail.contact', with: ['body' => $this->message]);
    }
}
