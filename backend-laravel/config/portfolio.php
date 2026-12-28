<?php

return [

    /*
    | The contact form sends to CONTACT_TO_EMAIL through Resend (RESEND_API_KEY).
    | Use onboarding@resend.dev as sender until your own domain is verified in Resend.
    */
    'contact' => [
        'to' => env('CONTACT_TO_EMAIL'),
        'from' => env('CONTACT_FROM_EMAIL') ?: 'Portfolio <onboarding@resend.dev>',
    ],

    /*
    | true only on your own computer (set by ./server.sh): /admin may create the account
    | in the browser. On the VPS, use ./server.sh login.
    */
    'allow_setup' => (bool) env('ALLOW_SETUP', false),

];
