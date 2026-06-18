# Changelog

All notable changes are documented here, following
[Keep a Changelog](https://keepachangelog.com/) and [SemVer](https://semver.org/).

## [0.2.0]

### Added
- A CLI to build the garden from a folder of notes.

### Changed
- Render real Markdown (escaped/safe) instead of a naive pass.
- Resolve `[[wikilinks]]` by note title to the correct slug, so links point at
  the real page and broken links are detected accurately.

## [0.1.0]

### Added
- Build a linked digital garden / wiki from Markdown notes with `[[wikilinks]]`.
