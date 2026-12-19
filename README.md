# colorado-springs-family-adventures

A public, mobile-friendly guide to family activities and getaway ideas in Colorado Springs, Colorado.

**Live site:** <https://nbdavisai123.github.io/colorado-springs-family-adventures/>

## How the site works

| File | Purpose |
| --- | --- |
| `index.html` | Self-contained HTML, CSS and JavaScript for the Colorado-blue guide, Pikes Peak banner, Colorado flag, activity cards, map, filters, weather, getaways and Interested list. Includes a dated fallback snapshot. |
| `data/events.json` | The validated public daily feed: guide date (`as_of`), events, available getaway offers and weather. The page loads this same-origin JSON when opened online. |
| `.nojekyll` | Serves the static files directly on GitHub Pages. |

GitHub Pages deploys from **main / (root)**. No sign-in is required to use the public guide. The page displays venue addresses only, not private family information. Event dates, prices and availability should be confirmed with the linked source before visiting.

## Daily update

[Refresh family guide](https://github.com/nbdavisAI123/colorado-springs-family-adventures/actions/workflows/refresh.yml) is scheduled for 9 AM America/Denver daily, including daylight saving time. GitHub can queue runs. Use Run workflow on main to retry a failed day. A current feed with a forecast is preserved on reruns.

The Python script checks curated source pages in `scripts/venues.json`, looks for family listings on Visit Colorado Springs, and requests the National Weather Service forecast for 80923. Calendar matches depend on source formatting and availability. Curated prices and hours require periodic review. No listings means the job fails and leaves the prior feed intact. If weather alone is missing, the panel displays an unavailable message.

Only `data/events.json` is committed by the job. It requests a Pages build and compares the served feed with the local file. This uses the built-in GitHub token with contents and Pages write access. No separate API keys are required.

## Weather: Colorado Springs 80923

- The weather panel is for ZIP **80923** (not the ZIP of an individual venue). The preferred source is the [National Weather Service point forecast for 80923](https://forecast.weather.gov/MapClick.php?lat=38.926735&lon=-104.714341), at an approximate public ZIP-area point.
- A reputable alternate is the [Weather Underground forecast for Colorado Springs 80923](https://www.wunderground.com/forecast/us/co/colorado-springs/80923). The panel identifies the **actual** source used, forecast date, and retrieval time in Mountain Time. A provider issue time appears only if available.
- The feed's weather object includes `zip_code`, `date`, `source_name`, `source_url`, `checked_at`, optional reported issuance time, conditions and available measurements. Unsupported or unknown values remain null; an unavailable forecast is explicitly labeled. The weather ZIP does not change event addresses.

## Interested list

Click **+ Interested** on an activity to save an independent snapshot in the separate Interested list. It contains the event's original title, full published date array and time text (Mountain Time), venue and address, price, description, available links for event information, directions and pictures, and guide date.

- Saved entries persist on reload and are independent of the daily feed. They remain in the list even when the original event disappears or changes; the page labels changed, absent and past listings. Confirm current availability with the venue.
- Click **Remove** within an Interested entry to delete it. **Copy interested list** makes a human-readable backup. The current-guide Interested filter only filters the current cards; it does not define the separate saved list.
- Storage is browser/device-local via `localStorage`. There is no account, cloud synchronization, shared family list or server-side storage. Clearing site data, private browsing, storage restrictions or a different browser/device/origin can make records unavailable. Downloaded HTML may have separate or restricted file-origin storage. If saving fails, the page warns that changes are temporary.
- The former ID-only favorites are migrated where a matching current or embedded event is available; unmatched IDs are retained as labeled placeholders. Historical dates/times that were never saved cannot be recovered reliably. The v2 snapshot list prevents deleted legacy IDs from reappearing.

## Verify a refresh

1. Check the Refresh family guide run and read any warnings about listings or weather.
2. Check the [commit history on main](https://github.com/nbdavisAI123/colorado-springs-family-adventures/commits/main/) for a new daily refresh commit. Confirm its change is limited to `data/events.json` and its guide date and weather date match the local date. The weather ZIP must be 80923 and its actual source and retrieval timestamp must be present, or the source must be honestly labeled unavailable.
3. Check [GitHub Actions / Pages deployment](https://github.com/nbdavisAI123/colorado-springs-family-adventures/actions) for a successful deployment of that commit. A push alone does not establish successful deployment.
4. Open the [public JSON feed](https://nbdavisai123.github.io/colorado-springs-family-adventures/data/events.json) and the [live guide](https://nbdavisai123.github.io/colorado-springs-family-adventures/). Reload or add a cache-busting query string if necessary. Compare the published JSON to the committed version, confirm activity cards and weather source/date/retrieval time render, and confirm the map and filters work. If the refresh failed or is pending, do not report it as current.
5. Optionally bookmark a current event, reload, confirm its dates and time remain, and remove only that test bookmark. After a subsequent daily update, confirm an existing Interested snapshot is still present even if the original event changed or disappeared. Do not edit the public feed merely to simulate a test.

## Image credits

- Pikes Peak from Garden of the Gods: [Hogs555, Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ppgog.JPG), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), resized and JPEG-compressed.
- [Colorado flag](https://commons.wikimedia.org/wiki/File:Flag_of_Colorado.svg): public-domain artwork.
- Map data and event images retain attribution and source/license links on the page; external pictures are linked when reuse rights have not been confirmed.
