<?php

namespace App\Http\Controllers;

use App\Http\Requests\ContactRequest;
use App\Mail\ContactMessage;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Mail;
use Throwable;

class ContactController extends Controller
{
    public function __invoke(ContactRequest $request): JsonResponse
    {
        // Pretend it worked, so bots don't try again
        if ($request->isBot()) {
            return response()->json(['ok' => true]);
        }

        $to = config('portfolio.contact.to');
        if (! $to || ! config('services.resend.key')) {
            Log::error('[contact] RESEND_API_KEY or CONTACT_TO_EMAIL is not set');
            abort(503, 'The contact form is not set up yet. Please email me directly.');
        }

        try {
            Mail::to($to)->send(new ContactMessage(...$request->safe(['name', 'email', 'message'])));
        } catch (Throwable $e) {
            report($e);
            abort(502, 'Sorry, the message could not be sent. Please try again later.');
        }

        return response()->json(['ok' => true]);
    }
}
