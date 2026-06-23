# Spotahome Milan Listing Data Recon

Captured: 2026-06-23

## Scope

Pages inspected:

- Search: `https://www.spotahome.com/s/milan`
- Listing: `https://www.spotahome.com/milan/for-rent:apartments/1615536`

No production scraper code was created.

## Findings Summary

Spotahome serves Milan listing data through a combination of server-rendered HTML, embedded hydration data, REST-style frontend API endpoints, and GraphQL.

- The search page is not a static-only page. It renders visible Milan results in HTML and embeds a large React Router hydration stream containing listing/search data.
- The page also embeds route/config JSON in `window['__SOYUZ_CONTEXT__']`.
- Search refreshes/marker pagination use GraphQL at `/marketplace/graphql`.
- Card/detail hydration can be obtained through the REST-style endpoint `/api/fe/marketplace/homecards` when called with `ids[]`.
- The canonical listing page embeds rich detail data in the HTML hydration stream. A direct `/api/fe/marketplace/rentable-unit/:rentableId` route exists in config, but probing it with visible ad id `1615536` returned `410 Gone`.

## Evidence

### Search HTML and Hydration

Raw `GET https://www.spotahome.com/s/milan` returned HTTP 200 HTML, about 989 KB.

Evidence observed in that HTML:

- SEO title: `Rent in Milan (Italy) - Furnished Housing: Apartments, Flats, Rooms | Spotahome`
- Visible rendered property cards, including:
  - `/milan/for-rent:apartments/1615536`
  - `/milan/for-rent:apartments/379405`
  - `/milan/for-rent:rooms/409099`
- `search-script-1` dataLayer payload included:
  - `searchCity: "milan"`
  - `searchPageNumber: 1`
  - `searchNumberResults: 7612`
  - `searchRawFilters.page: 1`
  - `searchRawFilters.sortBy: "DataScience-model5B-exploration"`
  - `searchRawFilters.flexibleMoveIn: 1`
  - `searchRawFilters.flexibleMoveOut: 1`
- `search-script-6` JSON-LD `SearchResultsPage` listed the first result URLs and images.
- A large `window['__SOYUZ_CONTEXT__']` script exposed frontend route config.
- A large `window.__reactRouterContext.streamController.enqueue(...)` script contained compact streamed loader data.

Conclusion: search result data is partly in rendered HTML/JSON-LD and more fully in embedded hydration data.

### Routes Exposed by `__SOYUZ_CONTEXT__`

The page config contained these marketplace routes:

- `graphql.marketplace`: `/marketplace/graphql`
- `api.marketplace.homecards`: `/api/fe/marketplace/homecards`
- `api.marketplace.markers`: `/api/fe/marketplace/markers/:cityId`
- `api.marketplace.rentable-unit`: `/api/fe/marketplace/rentable-unit/:rentableId`
- `api.marketplace.similars`: `/api/fe/marketplace/similars/:adId`
- `api.marketplace.places.details`: `/api/fe/marketplace/places/details`

### Search / Pagination Endpoint

Confirmed working endpoint:

`POST https://www.spotahome.com/marketplace/graphql`

Working operation:

```graphql
query MarkersBounds($cityId: String!, $filters: FiltersInput, $bounds: MapBounds, $limit: Int) {
  search(cityId: $cityId, filters: $filters, limit: $limit, bounds: $bounds) {
    totalMarkers
    markers {
      id
      coord
      instantBooking
      minimumPrice
      so
      totalCountMultilisting
    }
  }
}
```

Working variables:

```json
{
  "cityId": "milan",
  "filters": {
    "page": 1,
    "sortBy": "DataScience-model5B-exploration",
    "flexibleMoveIn": 1,
    "flexibleMoveOut": 1
  },
  "bounds": null,
  "limit": 12
}
```

Observed response:

- HTTP 200
- `data.search.totalMarkers: 7612`
- First marker IDs matched rendered HTML:
  - `1615536`
  - `379405`
  - `409099`
  - `240571`

Sample saved to `research/sample_list_response.json`.

Frontend bundle evidence:

- Search component chunk defined `query MarkersBounds(...) { search(...) { totalMarkers markers { ... }}}`
- It called `t.query({ query: ua, variables: { cityId, filters, bounds, limit } })`
- UI pagination used filter `page`, a marker paginator, and `itemsPerPage`.

Pagination mechanism:

- `filters.page` controls page number.
- `limit` controls returned marker count.
- The UI resets page to 1 when filters or map bounds change.
- For map searches, `bounds` is sent as `MapBounds`.

### Detail / Homecard Endpoint

Confirmed working endpoint:

`GET https://www.spotahome.com/api/fe/marketplace/homecards?ids%5B%5D=1615536&city=milan&page=1`

Observed response:

- HTTP 200
- JSON shape: `{ "ok": true, "data": { "homecards": [...] } }`
- First homecard included:
  - `id: 1615536`
  - `adId: 1615536`
  - `type: "apartment"`
  - `title: "2-bedroom flat for rent in Bovisa, Milan"`
  - `pricePerMonth: 1270`
  - `monthlyPrice`
  - photo URLs
  - features
  - reviews
  - first available date
  - booking conditions
  - offers
  - bedrooms/bathrooms
  - location
  - description

Sample saved to `research/sample_detail_response.json`.

Important caveat:

- `GET /api/fe/marketplace/homecards?city=milan&page=1` returned HTTP 200 but produced Madrid data, so city-only use of this endpoint is not reliable.
- `ids[]` is required for reliable retrieval of specific Milan card records.

### Listing Page Detail Data

Raw `GET https://www.spotahome.com/milan/for-rent:apartments/1615536` returned HTTP 200 HTML, about 501 KB.

Evidence observed:

- SEO title: `2-bedroom flat for rent in Bovisa, Milan (ref: 1615536) | Spotahome`
- Image preloads for the listing photos.
- `show-rentable-unit-...js` route chunk was preloaded.
- The React Router hydration stream contained rich listing detail terms and values, including:
  - listing costs and cost groups
  - monthly rent, condominium fee, utility inclusion
  - `ListingDetails`
  - bedrooms/bathrooms
  - house rules
  - feature flags such as furnished, elevator, equipped kitchen, washing machine, dishwasher, oven
  - photo list and captions
  - coordinates
  - offers
  - SEO metadata

Conclusion: canonical listing pages embed detail data in hydration JSON/stream, even without separate XHR after initial load.

### Endpoint That Did Not Work Directly

Probe:

`GET https://www.spotahome.com/api/fe/marketplace/rentable-unit/1615536`

Headers:

- `Accept: application/json`
- `X-Requested-With: XMLHttpRequest`
- `Referer: https://www.spotahome.com/milan/for-rent:apartments/1615536`
- browser-like `User-Agent`

Observed response:

- HTTP 410
- Body: `Gone`

Interpretation:

- The route exists in `__SOYUZ_CONTEXT__`, but visible ad id `1615536` is not accepted by that route as a `rentableId`, or the route is retired/gated.
- Use listing-page hydration or `homecards?ids[]=...` for this phase until the proper rentable-unit id mapping is identified.

## Required Headers

For GraphQL:

- `Content-Type: application/json`
- `Accept: application/json`
- `Referer: https://www.spotahome.com/s/milan`
- Browser-like `User-Agent`

For `homecards`:

- `Accept: application/json, text/plain, */*`
- `Referer: https://www.spotahome.com/s/milan`
- Browser-like `User-Agent`

No auth token was required for the successful probes.

## Query Parameters and Variables

Search page URL query/filter names observed in hydration:

- `page`
- `sortBy`
- `move-in`
- `move-out`
- `flexibleMoveIn`
- `flexibleMoveOut`
- `features[]`
- `type[]`
- `topology[]`
- `bathrooms[]`
- `bed`
- `budget`
- `poi`
- `poiLat`
- `poiLng`
- `rentalType[]`
- `areaId[]`
- `ids[]`
- `moveOutFrom`
- `moveOutTo`
- `moveInFrom`
- `moveInTo`
- `includeBlockedProperties`
- `verified`
- `noDeposit`
- `hasDeposit`
- `plan`

GraphQL search variables observed/confirmed:

- `cityId`: string, `milan`
- `filters`: `FiltersInput`, includes page/sort/filter fields
- `bounds`: `MapBounds`, nullable
- `limit`: integer

Homecards query parameters confirmed:

- `ids[]`: ad/listing id, e.g. `1615536`
- `city`: `milan`
- `page`: `1`

## Anti-Bot / Protection Observed

Observed protections and headers:

- Cloudflare is in front of the site.
- Responses set `__cf_bm` bot-management cookie.
- Responses set `connect.sid`.
- Cloudflare headers included `cf-ray`, `cf-cache-status`, and `server: cloudflare`.
- No CAPTCHA or hard block was encountered during low-volume probes.
- Direct API calls without prior browser cookies still worked for GraphQL search and `homecards?ids[]`.

Operational caution:

- Keep request volume low.
- Preserve browser-like headers and referer.
- Expect Cloudflare behavior to change under load or non-browser request patterns.

## Files Created

- `research/NOTES.md`
- `research/sample_list_response.json`
- `research/sample_detail_response.json`

## Recommended Next Roadmap Task

Phase 0 follow-up: decode the React Router streamed hydration payload for search and listing pages into structured JSON, then compare it against GraphQL marker results and `homecards?ids[]` records to define the minimal, stable data contract for a future scraper.
