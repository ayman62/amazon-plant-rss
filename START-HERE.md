# Installation
1. Confirm Amazon permits your public RSS and Pin Generator use of product content, including image reuse and caching. Register relevant sites with Associates. Do not deploy until permitted. No image files are downloaded by this script.
2. Upload update_amazon.py to the root of https://github.com/ayman62/amazon-plant-rss. Keep existing files.
3. On GitHub choose Add file > Create new file. Name it .github/workflows/update-feed.yml and paste the YAML from this package. Commit to main. On Linux Ctrl+H shows the hidden .github directory.
4. Settings > Pages > Build and deployment > Source: GitHub Actions (not Deploy from a branch).
5. Existing repository secrets: AMAZON_CREDENTIAL_ID, AMAZON_CREDENTIAL_SECRET, AMAZON_CREDENTIAL_VERSION. Current versions 3.1, 3.2, 3.3 supported. No secrets belong in files.
6. Actions > Update Amazon RSS Feed > Run workflow > main. Check the run logs. Feed: https://ayman62.github.io/amazon-plant-rss/public/feed.xml
7. Once successful, connect this URL in Pin Generator. Verify images and affiliate disclosure on resulting pins before enabling publishing.

Schedule: 06:00 UTC daily, approximate. Up to ten results; repeat searches may return the same products. GUIDs are stable by ASIN. Publication dates are stable only if the previous XML is available locally; Pages artifact deployment does not persist dates between runs. Configure Pin Generator deduplication by GUID or URL if available. No price data included. GitHub schedules can be delayed or disabled after inactivity. If an API run fails, the previous Pages deployment remains live; monitor and unpublish stale content when required by Amazon terms. Live API and Pin Generator compatibility have not been tested with your credentials.

Official API docs: https://affiliate-program.amazon.com/creatorsapi/docs/en-us/get-started/using-curl
