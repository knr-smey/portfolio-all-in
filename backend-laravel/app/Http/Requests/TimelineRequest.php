<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/** Same limits as app/utils/timeline.ts, which checks the form before sending. */
class TimelineRequest extends FormRequest
{
    public function rules(): array
    {
        return [
            'entries' => ['present', 'list', 'max:50'],
            'entries.*' => ['array'],
            'entries.*.slug' => ['sometimes', 'uuid', 'distinct'],
            'entries.*.isPublic' => ['sometimes', 'boolean:strict'],
            'entries.*.period' => ['required', 'string', 'max:200'],
            'entries.*.title' => ['required', 'string', 'max:200'],
            'entries.*.place' => ['required', 'string', 'max:200'],
            'entries.*.description' => ['nullable', 'string', 'max:2000'],
            'entries.*.highlights' => ['nullable', 'list', 'max:20'],
            'entries.*.highlights.*' => ['nullable', 'string', 'max:200'],
        ];
    }

    public function messages(): array
    {
        return [
            'entries.*.period.required' => 'Please add the years.',
            'entries.*.title.required' => 'Please add a title.',
            'entries.*.place.required' => 'Please add the place.',
            'entries.*.*.max' => 'Please keep it under :max characters.',
            'entries.*.highlights.max' => 'Please use up to :max lines.',
        ];
    }

    /** Only the known fields, without empty ones. */
    public function entries(): array
    {
        // Wildcard validation may insert keys out of order when optional fields differ.
        $entries = $this->validated('entries');
        ksort($entries);

        return array_map(fn (array $entry) => array_filter([
            'slug' => $entry['slug'] ?? null,
            'isPublic' => $entry['isPublic'] ?? true,
            'period' => $entry['period'],
            'title' => $entry['title'],
            'place' => $entry['place'],
            'description' => $entry['description'] ?? null,
            'highlights' => array_values(array_filter($entry['highlights'] ?? [], filled(...))),
        ], filled(...)), $entries);
    }
}
