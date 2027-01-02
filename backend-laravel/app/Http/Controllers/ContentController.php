<?php

namespace App\Http\Controllers;

use App\Models\ContentEntry;
use App\Services\Catalog;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Validation\Rule;
use Illuminate\Validation\ValidationException;

class ContentController extends Controller
{
    public function index(Catalog $catalog)
    {
        return response()->json($catalog->entries())->header('Cache-Control', 'no-store');
    }

    public function admin(Catalog $catalog)
    {
        return ['entries' => $catalog->entries(true), 'slots' => Catalog::SLOTS];
    }

    public function toolVisibility(Request $request, int $id)
    {
        $values = $request->validate(['isPublic' => 'required|boolean:strict']);
        $tool = ContentEntry::where('kind', 'tool')->findOrFail($id);
        $tool->is_public = $values['isPublic'];
        $tool->updated_by = $request->user()->id;
        $tool->save();

        return ['isPublic' => $tool->is_public];
    }

    public function save(Request $request, ?int $id = null)
    {
        return DB::transaction(function () use ($request, $id) {
            $row = $id ? ContentEntry::whereIn('kind', array_keys(Catalog::SLOTS))->lockForUpdate()->findOrFail($id) : new ContentEntry;
            $request->validate([
                'kind' => ['required', Rule::in($id ? [$row->kind] : Catalog::CREATABLE)],
                'slug' => ['required', 'string', 'max:90', 'regex:/^[a-z0-9]+(-[a-z0-9]+)*$/D',
                    Rule::unique('content_entries')->where('kind', $request->input('kind'))->ignore($row->id)],
                'position' => 'required|integer|min:0|max:1000000',
                'isPublic' => 'required|boolean:strict',
                'data' => 'required|array', 'media' => 'present|list|max:60',
                'media.*.asset' => 'required|integer|exists:media_assets,id',
                'media.*.slot' => 'required|string|max:100',
                'media.*.alt' => 'nullable|string|max:300',
                'media.*.crop' => 'nullable|in:left top,center,right top,center top,center bottom',
            ]);
            $kind = $request->input('kind');
            abort_if($id && $request->slug !== $row->slug, 422, 'Published identifiers cannot change.');
            $row->kind = $kind;
            $row->slug = $request->slug;
            $row->position = $request->position;
            $row->is_public = in_array($kind, ['profile', 'page', 'site']) || $request->isPublic;
            $row->updated_by = $request->user()->id;
            $row->data = $this->fields($request, $row);
            $row->save();

            $allowed = Catalog::SLOTS[$kind];
            if ($kind === 'post') {
                foreach ($row->data['sections'] as $section) {
                    $allowed[] = 'section-'.$section['id'];
                }
            }
            DB::table('entry_media')->where('entry_id', $row->id)->delete();
            $counts = [];
            foreach ($request->input('media') as $item) {
                $slot = $item['slot'];
                $position = $counts[$slot] ?? 0;
                $asset = DB::table('media_assets')->where('id', $item['asset'])->first();
                if (! in_array($slot, $allowed, true) || ($position && $slot !== 'gallery') ||
                    ! $asset || (($slot === 'cv') !== ($asset->mime_type === 'application/pdf'))) {
                    throw ValidationException::withMessages(['media' => 'Invalid file or duplicate image slot.']);
                }
                if (in_array($slot, ['portrait', 'cover', 'gallery']) && blank($item['alt'] ?? null)) {
                    throw ValidationException::withMessages(['media' => 'Add alternative text for '.$slot.'.']);
                }
                DB::table('entry_media')->insert([
                    'entry_id' => $row->id, 'asset_id' => $asset->id, 'position' => $position,
                    'slot' => $slot, 'alt' => $item['alt'] ?? null, 'crop' => $item['crop'] ?? null,
                ]);
                $counts[$slot] = $position + 1;
            }
            if (($kind === 'profile' && empty($counts['portrait'])) ||
                ($kind === 'project' && $row->is_public && empty($counts['cover'])) ||
                ($kind === 'technology' && ! $row->data['icon'] && empty($counts['logo']))) {
                throw ValidationException::withMessages(['media' => 'Select the required portrait, cover or logo.']);
            }

            return ['id' => $row->id];
        });
    }

    public function destroy(int $id)
    {
        ContentEntry::whereIn('kind', Catalog::CREATABLE)->findOrFail($id)->delete();

        return response()->noContent();
    }

    private function fields(Request $request, ContentEntry $row): array
    {
        $line = 'required|string|max:300';
        $text = 'required|string|max:12000';
        $link = ['required', 'string', 'max:2048', 'not_regex:~[\s\x00-\x1f\x5c]~', 'regex:~^(?:/(?!/)|https://[^/?#]+)~i'];
        $rules = match ($row->kind) {
            'profile' => [
                'availability' => 'nullable|string|max:60', 'headline' => $line, 'soft' => 'nullable|string|max:120',
                'intro' => $text, 'primary' => $line, 'secondary' => $line, 'primaryLink' => $link, 'secondaryLink' => $link,
                'stats' => 'required|list|size:3', 'stats.*' => 'array:label,value', 'stats.*.label' => $line,
                'stats.*.value' => 'nullable|string|max:12', 'name' => $line, 'role' => $line, 'email' => 'required|email|max:254',
                'bio' => 'present|list|max:30', 'bio.*' => $text, 'cvLabel' => $line,
                'socials' => 'present|list|max:30', 'socials.*' => 'array:href,label', 'socials.*.label' => $line, 'socials.*.href' => $link,
            ],
            'site' => [
                'name' => $line, 'description' => $text, 'footer' => $line, 'skipLink' => $line, 'themeToLight' => $line, 'themeToDark' => $line,
                'nav' => 'present|list|max:20', 'nav.*' => 'array:label,to,hideOnSmall', 'nav.*.label' => $line,
                'nav.*.to' => $link, 'nav.*.hideOnSmall' => 'required|boolean:strict',
            ],
            'page' => array_fill_keys(array_keys($row->data), $text),
            'skill_group' => ['title' => $line, 'skills' => 'required|list|max:80', 'skills.*' => $line],
            'technology' => ['name' => $line, 'icon' => ['present', 'nullable', Rule::in([$row->data['icon'] ?? null])]],
            'tool' => ['name' => $line, 'description' => $text, 'icon' => ['required', Rule::in([$row->data['icon']])],
                'labels' => 'required|array:'.implode(',', array_keys($row->data['labels'])),
                ...array_fill_keys(array_map(fn ($k) => 'labels.'.$k, array_keys($row->data['labels'])), $text)],
            'project' => [
                'title' => $line, 'year' => 'required|integer|between:1900,2200', 'summary' => $text,
                'url' => 'nullable|url:https|max:2048', 'repo' => 'nullable|url:https|max:2048',
                'tags' => 'present|list|max:30', 'tags.*' => $line, 'caseStudy' => 'required|array:challenge,solution,result',
                'caseStudy.challenge' => $text, 'caseStudy.solution' => $text, 'caseStudy.result' => $text,
            ],
            'post' => [
                'title' => $line, 'type' => 'required|in:roadmap,tip,news', 'summary' => $text, 'date' => 'required|date_format:Y-m-d',
                'sections' => 'required|list|max:80', 'sections.*' => 'array:id,title,body,points,links',
                'sections.*.id' => 'required|string|alpha_dash:ascii|max:80|distinct',
                'sections.*.title' => $line, 'sections.*.body' => $text,
                'sections.*.points' => 'present|list|max:80', 'sections.*.points.*' => $text,
                'sections.*.links' => 'present|list|max:30', 'sections.*.links.*' => 'array:label,href',
                'sections.*.links.*.label' => $line, 'sections.*.links.*.href' => $link,
            ],
        };
        $data = validator($request->input('data'), $rules)->validate();
        if ($row->kind === 'profile') {
            $data['availability'] ??= '';
            $data['soft'] ??= '';
        }

        return $data;
    }
}
