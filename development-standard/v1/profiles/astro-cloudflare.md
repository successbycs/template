# Astro and Cloudflare pilot profile

Use the target repository's actual commands and lockfile; do not assume an npm script exists. Delano's quick check is `npm test` and its full check is `npm run verify`. The latter includes static builds, isolation and local deployment dry runs. A dry run does not verify account access, domains, deployment or live delivery. Keep tokens, account IDs, domains and customer assets outside shared code. Production actions require their own authority.
