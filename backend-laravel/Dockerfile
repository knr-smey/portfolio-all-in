# Site API (contact form, dashboard) on FrankenPHP: PHP and its web server in one container.
FROM composer:2 AS vendor
WORKDIR /app
COPY composer.json composer.lock ./
RUN composer install --no-dev --no-scripts --no-autoloader --prefer-dist --no-interaction
COPY . .
RUN composer dump-autoload --no-dev --optimize --no-scripts

FROM dunglas/frankenphp:1-php8.4 AS base
RUN install-php-extensions pdo_pgsql opcache \
    && mv "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
WORKDIR /app
ENV LOG_CHANNEL=stderr
RUN printf "upload_max_filesize=8M\npost_max_size=10M\n" > "$PHP_INI_DIR/conf.d/uploads.ini"

FROM base
COPY --from=vendor /app .
# Runs without admin rights
RUN useradd -r -s /usr/sbin/nologin appuser \
    && mkdir -p storage/app/private storage/framework/views storage/framework/cache storage/logs bootstrap/cache \
    && chown -R appuser storage bootstrap/cache /data /config \
    && setcap -r /usr/local/bin/frankenphp
USER appuser
EXPOSE 8000
CMD ["sh", "start.sh"]
