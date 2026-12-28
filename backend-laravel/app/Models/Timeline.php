<?php

namespace App\Models;

use App\Enums\TimelineKind;
use Illuminate\Database\Eloquent\Attributes\Fillable;
use Illuminate\Database\Eloquent\Model;

/** One saved list (experience or education), in the order it shows on the site. */
#[Fillable(['kind', 'entries'])]
class Timeline extends Model
{
    protected function casts(): array
    {
        return [
            'kind' => TimelineKind::class,
            'entries' => 'array',
        ];
    }
}
