<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/** Same limits as app/utils/contact.ts, which checks the form before sending. */
class ContactRequest extends FormRequest
{
    /** Bots fill every field, also the hidden "company" one. */
    public function isBot(): bool
    {
        return $this->filled('company');
    }

    public function rules(): array
    {
        if ($this->isBot()) {
            return [];
        }

        return [
            'name' => ['required', 'string', 'max:100'],
            'email' => ['required', 'string', 'email', 'max:254'],
            'message' => ['required', 'string', 'min:10', 'max:2000'],
        ];
    }

    public function messages(): array
    {
        return [
            'name.required' => 'Please enter your name.',
            'name.max' => 'Please keep your name under :max characters.',
            'email.required' => 'Please enter your email.',
            'email.*' => 'This email doesn’t look right.',
            'message.required' => 'Please write a message.',
            'message.min' => 'Please write at least :min characters.',
            'message.max' => 'Please keep it under :max characters.',
        ];
    }
}
