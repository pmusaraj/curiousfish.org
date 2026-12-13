# Harta privacy policy

[curiousfish.org](/) / [harta](/harta) / privacy

How Harta handles location, search, voice input, and iCloud sharing.

- [Overview](/harta)
- [Support](/harta/support)
- [Privacy](/harta/privacy)

Updated December 13, 2026.

Harta has no user accounts, no developer backend, no ads, and no analytics or tracking SDKs.

## Data stored on your device

Saved places (names, coordinates, custom icons, and colours), recent searches, and app preferences stay on your device. You can delete saved places or clear recent searches in the app at any time.

## Voice search

Voice search records only while you ask a question. Speech recognition and command extraction run on your device, and voice audio and transcripts are never saved or uploaded. Built-in Apple Speech may require a language download from Apple.

Optional Parakeet and Cohere Transcribe 2 Nano speech models are downloaded from Hugging Face only if you choose them in Settings, and can be removed in Settings at any time. Unmatched spoken destination queries are sent as text to the search service, the same as typed searches.

## Location

Harta uses your location to centre the map, bias nearby searches, calculate routes, and provide turn-by-turn guidance. Location updates pause when the app moves to the background, except during an active navigation session so guidance continues while the screen is locked. Tapping End stops navigation and background tracking. Your live location is never shared with other users.

## Optional iCloud sharing

Personal saved places stay on your device unless you turn on shared lists. When you share a list, those saved places are stored in Apple iCloud (CloudKit) and synced only with participants you invite, with view-only or editing access. Recent searches and live location are never uploaded or shared. You can remove participants or stop sharing in Settings at any time.

## Third-party services

When online features are used, Harta sends only the information needed to handle each request:

- OpenFreeMap receives map tile requests.
- Stadia Maps receives search text (including partial queries), selected place identifiers, and your current location or map centre as search bias (named locality searches omit coordinate bias). Stadia Maps Valhalla receives origin, destination, travel mode, and rerouting coordinates for walking and cycling routes, and as a fallback for driving routes.
- TomTom receives station or search-area coordinates when checking live EV charger availability, and origin, destination, and rerouting coordinates when live-traffic driving routing is active.
- Apple iCloud stores shared saved-places lists if you enable sharing.
- Hugging Face serves optional local voice model downloads when selected in Settings.

These providers receive your device IP address as part of normal network requests.

## Contact

For privacy questions, reach out via [Bluesky](https://bsky.app/profile/musaraj.com) or [GitHub](https://github.com/pmusaraj).
