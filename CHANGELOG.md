# Changelog

All notable changes to audex-web are recorded here. The format is based on
[Keep a Changelog](https://keepachangelog.com/), and the project aims to
follow [Semantic Versioning](https://semver.org/). Pre-1.0, so the API and
data model may still change between releases. `VERSION` at the repo root is
the source of truth CI stamps every image with; bump it alongside an entry
here whenever there's something worth shipping.

## [0.10.1] - 2026-12-15

### Security
- **Only update admins can update Webdex.** The one-click update uses the host's Docker socket, which is root on that
  host. A new `UPDATE_ADMINS` setting (ABS usernames or emails, comma-separated) limits who sees and can press
  Settings → Update now. Left blank, anyone signed in still can, as before.

## [0.10.0] - 2026-11-25

What Webdex picks up from the Audex app.

### Added
- **Word-by-word read-along.** With a read-along map and the audiobook playing, the reader marks the sentence being
  read and lights up each word as it's spoken. On by default; Settings → Reading → "Read-along highlight" turns it off.
- **Marks on the sliders.** The reader's bookmark marks can be tapped to jump there, and both the player and the reader
  show a faint mark at the furthest point you've reached (in either format) — tap it to go back to it. It disappears
  once the book is finished.
- **Podcasts (optional — off until you switch it on in Settings → Extras).** A Podcasts page with the shows in your
  Audiobookshelf podcast libraries and their episodes, which play in the normal player and keep their own place.
  "Check for new episodes", "Hide played", and "＋ Add a show": search by name or paste an RSS address, preview it,
  and subscribe (Audiobookshelf then downloads new episodes by itself). Subscribing needs an Audiobookshelf account
  with upload rights.
- **Colours from the cover (optional — Settings → Extras).** The accent colour follows the cover of the book or show
  you're looking at, else the one playing — a deeper shade on a light screen, a lighter one on a dark screen.

### Changed
- **A finished book starts again from the beginning** — in the player and the reader — instead of opening on its last
  minute or last page ("You'd finished this one — starting again from the beginning").
- **The ebook keeps pace while you listen.** As the audiobook plays, the ebook's saved % moves forward with it, so the
  two percentages agree even if you never open the ebook. It only moves forward, never past the audio, and never to
  the end (finishing is the audiobook's call). Opening the ebook then lands on the sentence being listened to.
- **ⓘ instead of explanations everywhere.** The book page, player, reader panels, read-along maps and Settings show a
  short label with an ⓘ; the explanation opens when you tap it.

## [0.9.5] - 2026-11-25

### Fixed
- **The player no longer stops and jumps while you listen.** When another device (or another sync) saved a different
  place, the player paused and moved there by itself — even when both places were the same ("22:09:00 (this one was
  at 22:09:00)"). Now:
  - the same place, give or take 30 seconds, isn't a move at all: it just carries on;
  - a really different place keeps playing here and asks — "Your place moved on another device: Go there / Stay
    here", on whatever page you're on. "Stay here" saves your place over the other device's.
- **Go back.** After moving to another device's place, the player offers "Go back to 22:09:00" to return in one tap.

## [0.9.4] - 2026-11-06

### Changed
- **Another device read on: you are asked.** When Audex or another tab has read further than you, the reader no longer
  moves the page by itself. A small bar offers "Go there" or "Stay here"; staying keeps your place.

## [0.9.3] - 2026-11-02

### Added
- **Dictionary.** Select a word in the reader (double-click, or long-press on a phone) and its meaning opens: how it is
  spelled and pronounced (with a button to hear it), each part of speech with its senses, an example and similar words
  — tap one to look it up. A box in the card looks up any other word. Words are looked up through the server, so your
  address never reaches the dictionary sites. Appearance → "Look up selected words" switches it off.

### Changed
- **Listen and Read on the cover.** A book's page now has the two buttons on the cover itself, the same size and
  side by side, with how far you are in each; a book with only one of them shows just that one.
- **Webdex.** The browser tab, the menu and the sign-in page now say Webdex, and the address is
  https://webdex.bellaybestia.no (the old audexweb address redirects to it).

## [0.9.2] - 2026-10-31

### Added
- **Stats.** A new Stats page (in the side menu): hours listened and pages read — today, this week, this month and all
  time — and the history by day, week, month, year or book. A Records view shows your best week, month and year for
  listening and for pages, your current and longest streak of days, your busiest day and weekday (with a chart of every
  weekday), what you do on a day you do it, your reading pace in pages per hour, and how your time splits between
  listening and reading. Listening comes from Audiobookshelf, so it includes every device since the start. Pages are
  counted by the reader as you turn them one at a time (jumping, going back and flicking past pages don't count),
  starting now — earlier reading has no page record.
- **One row of controls in the reader**, like the Audex app: previous chapter, previous page, 30 s back, play, 30 s
  forward, next page, next chapter, with the chapter's name above (it opens the contents). With an audiobook the
  chapter buttons move the page and the audio together; without one they move the text.
- **Back up on resume.** Settings → Playback: the most Play steps back after a pause (off, 5, 10 or 30 s). It steps
  back as far as you were away, up to that limit — the default is 10 s.

### Changed
- **The page and the audiobook move together.** Turn a page and the narration jumps to the first words on it, playing or
  paused; move the audio (the 30 s buttons, a chapter skip, the scrubber) and the page follows. Before, the page only
  followed while the audio was playing, and a page turn didn't move the audio. The switch (⇄ in the reader's control
  row, and "Page and audiobook together" in the Read-along panel) turns both directions off.
- **A chapter skip that forgives a slip.** After skipping a chapter forward, the first skip back returns you to the spot
  you skipped from, the second goes to the start of that chapter, and the third to the start of the one before — in the
  player and in the reader.
- The Read-along panel lost its explanatory paragraphs; the controls say what they do.

## [0.9.1] - 2026-10-19

### Fixed
- **"Update to vX" no longer looks dead.** The button used to hold the whole image download inside one request, so the
  page sat on "Updating…" with nothing to show, and a reverse proxy could cut the request off before a slow download
  finished. The update now starts at once and the page shows each step right under the button — "Downloading the new
  version…", "Swapping the container…" — waits up to 10 minutes for the new version to come back, and reloads itself
  when it has. If it fails, the real reason is shown ("Pull of … failed: unauthorized", "Couldn't start the updater: …")
  instead of a step name, and the Activity log records it too. Pressing it twice doesn't start two updates.
- **"What's new" now matches the version you are running.** The changelog the page shows was a separate copy that had
  to be remembered at every release and had fallen a release behind (it lacked 0.8.0 entirely), so after updating the
  notes still described the old version. The image build now takes the real `CHANGELOG.md`, the browser no longer keeps
  an old copy, and a test fails if `VERSION` and the newest changelog entry disagree.

## [0.9.0] - 2026-10-19

### Added
- **Kindle books open in the reader.** Books Audiobookshelf holds as AZW3 (also `.azw`, `.mobi` and `.prc` files that
  carry the newer KF8 format) are decoded in Audex Web itself, the way the Audex app has done since 0.4.61.0, so the
  Read button, bookmarks, chapter names and reading progress work for them like for any EPUB. Nothing is converted on
  disk and ABS's file is left alone. Checked page-for-page against an independent converter (KindleUnpack) on real
  books. Books it can't open say why instead of showing a blank page: protected by DRM, a fixed-layout (comic or
  print-replica) book, an old MOBI 6 file with no newer half, or a download that was cut short.

### Fixed
- **A tab left open no longer undoes your progress from the phone.** Every save of your place now says which place this
  tab last knew Audiobookshelf held. If another device has saved a different one since (you listened or read on the
  phone), the older tab is refused instead of replacing it, and follows the phone: when you come back to the tab, when
  you press Play after a while, and about once a minute while it sits paused. It says so ("Continued from your other
  device — 3:12:40 (this one was at 1:05:00)") and never writes the old place back, whether by playing, turning a
  page, or closing the tab. The same goes for reading.
- **The place is saved the moment you pause or jump**, not up to 15 seconds later: on pause, 2 seconds after a seek,
  and the instant the tab is hidden. Before, closing the laptop lid right after pausing could lose it.
- **A save that fails is no longer silent.** The player shows "Place saved 14:32", turning red with "Your place isn't
  reaching the server — retrying" when it can't reach Audiobookshelf, and keeps retrying (also when you pause, and as
  soon as the network is back) instead of waiting for the next listening tick.

## [0.8.0] - 2026-10-11

### Added
- **Read-along maps, with dates.** The reader's Read-along panel and the player list every map built for the book with
  the day and time it was made (in your browser's regional format), which one is in use and which is the default. Use
  another map just for yourself, go back to the default, or ask for a new one: "Re-align" takes seconds (from the saved
  transcript), "Re-transcribe" listens to the audio again (hours). A new map is added next to the others and never
  replaces them; deleting old maps and choosing the default for everyone is done in Codex by an admin.
- **Dates in the library.** Sorted by "Recently added", each book shows when it was added; sorted by "Release date", its year.

### Fixed
- Read-along calls now carry your linked Codex key (Settings → Codex). Codex requires it to start a build and, in its
  strict mode, for every read-along call, so building a map from Audex Web was being refused.

## [0.7.9] - 2026-10-11

### Fixed
- **Reading and listening meet on the exact sentence, like in the Audex app.** Switching from the text to the audio
  now starts the narration at the first sentence on your page (the reader saves the page's first text beside your
  position) instead of a guess from how far down the chapter you were, which could land tens of seconds off.
  Switching from the audio to the text opens the book on the sentence being spoken, and "follow the audio" turns the
  page to it the same way. The last page turn is also saved when you close the tab or switch away, so going straight
  to the audiobook doesn't start a page behind.

### Changed
- **Chapters with the book's real names when the file only counts them.** An audiobook that lists nothing but
  "Chapter 1 … Chapter 78" (counting the credits and the book summary, so the book's chapter 1 showed as Chapter 3) is
  now named from the ebook's own contents — "Chapter 1: A Person the Other Used to Know" — placed exactly where the
  read-along map says each one is spoken. It needs the book's ebook and a finished read-along map, and is skipped when
  Codex has already heard the narrator name most of the chapters. "Thank you for reading…", summaries, recaps, outros
  and closing credits are no longer numbered as chapters. See `docs/CHAPTERS.md`.

## [0.7.8] - 2026-10-11

### Added
- **Chapter names and numbers now come from what the narrator says**, when Codex has listened to the book. The player,
  the mini player, the lock-screen card and the book page show the real "Chapter 1: Suicide Kings" instead of a number
  guessed from the file ("Chapter 2: Salvation's Reach - Chapter 1"); Prologue, Epilogue and the credits are named and
  unnumbered. Books Codex hasn't listened to yet look exactly as before. See `docs/CHAPTERS.md`.

## [0.7.7] - 2026-10-08

### Fixed
- **The ebook reader never showed which chapter you were in.** The chapter name lived in the title bar, which folds
  away until the mouse is over it, so while reading it was invisible. It now stays on screen in the thin strip at
  the top of the page, and reads **"Chapter 33: The Gate"** (same wording as the audio player) when the book's own
  contents name the number. Front matter and unnumbered entries ("Cover", "The Gate") are shown as the book has
  them rather than being given a number the book never gave them.

## [0.7.6] - 2026-10-08

### Changed
- **One set of bookmarks for Audex and Webdex.** Every bookmark is now kept in Audiobookshelf, including those of
  a book with no audiobook (before, those stayed in Webdex only), and each says **when** it was made and **which
  app and device** made it ("via Webdex · Chrome on Linux" / "via Audex · Google Pixel 8"). Webdex shows the time
  and origin in the reader's Bookmarks and the player's list, and moves bookmarks it kept for ebook-only books into
  Audiobookshelf the next time you open that book. The rules are in `docs/BOOKMARKS.md` (same in Audex).
- **Auto "Left off" markers in the audio player** are now named like Audex's ("Left off · 1:23:45") instead of a device
  and clock string.

### Added
- **Previous / next chapter buttons** beside the 30-second skips in the audio player (and on the OS media controls).
  Previous restarts the current chapter, or goes back one when you're just past its start.
- **Chapters read "Chapter 33: The Gate"** on the player's title screen, in the chapter list and on the book page.
  The number is the book's own: front and back matter (opening credits, contents, dedication, prologue,
  epilogue, acknowledgements) stays in the list as its own named entry without a number. Same rules as Audex
  (`docs/CHAPTERS.md`).

### Fixed
- **Chapter numbers off by one or two.** The player's chapter list numbered rows by position, which counts front
  matter (opening credits, dedication, prologue) that the book's own chapter numbers don't — so the book's
  Chapter 25 showed as 26. The number is now the book's own (see above).

## [0.7.5] - 2026-10-07

### Changed
- **The reader's title bar folds away like the bottom controls.** Only a slim strip stays at the top of the book;
  the title bar (Library, title and chapter, text size, page layout, full screen) slides in when the mouse is over
  the strip or keyboard focus is in it, and folds back when you move off. On a phone, tap the strip to open it —
  it closes by itself after a few seconds. The book now gets the whole height back.

## [0.7.4] - 2026-10-07

### Fixed
- **Webdex now merges what Audex and Codex merge.** Audex showed an audiobook and its ebook as one book but Webdex
  kept splitting them. Webdex now follows Codex's own merges (Codex reports which Audiobookshelf items it merged
  — needs the matching Codex update) and uses the same series-aware matching as Audex: a series and volume
  recovered from a bare title ("Dungeon Crawler Carl Book 3"), "same series + same volume" joining two editions
  whose titles differ, and the title cleanup that drops a "<Series> 13:" prefix. Different volumes of a series
  still never join. Audex's own test cases are in Webdex's test suite.

### Added
- **A merge made in Webdex now reaches Codex.** *Merge with another edition* also merges the two works in Codex
  (and *Not the same book* tells Codex to keep them apart), so Audex, Codex and Webdex agree. If Codex isn't linked,
  doesn't have both editions, or refuses, the page says so instead of staying silent.

## [0.7.3] - 2026-10-07

### Fixed
- **"Still says v0.5.2 even though things updated" — the update looked like it failed forever.** The app image
  stamps its version into an `APP_VERSION` environment variable, and the one-click updater copied the running
  container's *whole* environment into the new one — so the new code ran labelled with the OLD version, kept
  offering the same update, and never settled. The updater now carries over only the settings *you* made (not
  what the old image baked in, never `APP_VERSION`), and the app also reads its version from a file shipped in
  the image, so a stale variable can't misreport it. After this update the version is right and "Update" stops
  re-appearing.
- **Audiobook and ebook splitting apart again.** Merging only changed Audiobookshelf's metadata, and Codex's
  periodic correction of Audiobookshelf could change it back. Merges (and "Not the same book") are now remembered
  by Webdex itself and applied first, so they hold whatever the metadata does. Automatic matching also now
  compares the authors Audiobookshelf lists as well as Codex's corrected ones, so a correction on only one
  edition can't separate them.

### Added
- **Not the same book** (book page, on a merged book): shows the two editions separately from now on.

## [0.7.2] - 2026-10-07

### Added
- **Font type.** The Reader's Appearance panel now has a font list — the book's own, Serif, Sans-serif,
  Monospace, Georgia, Palatino, Times New Roman, Arial, Verdana, Courier New — and **Other…** to type any font
  installed on your device.
- **Text spacing.** Line, paragraph, letter and word spacing sliders, each with a Reset back to *the book's
  own* (nothing is overridden until you move one). Saved per person like the rest of the appearance.
- Both are in the Audex app too, with the same names and ranges (`docs/READER_APPEARANCE.md`).

## [0.7.1] - 2026-10-07

### Fixed
- **One-click update now keeps the container's Docker network(s), labels, aliases, extra hosts and DNS.** The
  updater re-created the app with the same environment, volumes and ports but dropped its network — so a
  container on a stack/proxy network came back on the default one, losing its reverse proxy and anything it
  reaches by name (Codex, Audiobookshelf…). Other networks are re-attached after it starts.
- **It finds itself even when it isn't called "audex-web".** Portainer stacks name containers
  `<stack>-<service>-1`; the updater now falls back to looking itself up by its own container id, and uses the
  real name for the swap, instead of failing with "couldn't find the running container".

### Added
- **Test connections → update checks:** finds this container (and shows the networks it keeps), and tests that
  both images can be pulled from this server — the app from ghcr.io and the small helper from Docker Hub
  (including Docker Hub's rate limit) — so a failing update points at its cause.

## [0.7.0] - 2026-10-07

### Added
- **Reader → Appearance.** Text size in **points** like any word processor — type any size 9–48 pt, pick
  from the list, or step with A−/A+ through 9 10 11 12 13 14 15 16 18 20 … 48 — and **Normal** is back to
  12 pt, the book's own size. Choose the **font** (the book's own, serif, sans-serif, monospace) and the
  **colours**: *Auto* follows your device's light/dark mode (live), or pick Light, Sepia, Dark, or **Custom**
  text and background colours with a live sample. Saved per person, so every browser agrees. The exact same
  model (and wording) is in the Audex app — see `docs/READER_APPEARANCE.md`.
- **Check for updates** button, always visible, that says what it found — including *why* it couldn't (GitHub
  unreachable, wrong repo…) instead of quietly showing "Up to date".
- **Connections → Test connections.** Tries Audiobookshelf, Codex (reachable, your account, read-along),
  GitHub and Docker right now and reports exactly what failed and why (DNS, refused, timeout, certificate,
  HTTP 401/403/404…).
- **Activity log (Settings).** Every sync, Codex push, listening/reading save, update check and update, with
  the reason when it failed; "Failures only" filter, Refresh, Clear.

### Fixed
- **Failures talking to Codex left no trace.** The answer to the listening-position push was thrown away, so
  a Codex that rejected or couldn't be reached looked fine. It is now checked and logged with the reason.
- The update check no longer reports "Up to date" when the check itself failed.

### Changed
- The reader's page colours now **follow the device's light/dark mode by default** (it was always white).
  Text size is in points instead of percent (an existing 100% becomes 12 pt).

## [0.6.3] - 2026-10-07

### Added
- **Codex's checked metadata.** Audiobookshelf's metadata is often wrong and gets fixed in Codex. With
  `CODEX_URL` set, the library, series, authors, narrators, search, detail page and now-playing data use
  Codex's author / narrator / series + position / year / description whenever Codex has one (else
  Audiobookshelf's) — so a book Codex moved into a series groups and sorts there. Fetched in batches of 200 via
  Codex's `/audex/meta`, cached for 5 minutes, and any Codex problem (down, slow, older version) silently falls
  back to Audiobookshelf. A hand-picked Codex cover replaces the cover; enriched covers don't.
- **Settings → Codex sync → "Use Codex's metadata"** (per person, on by default).
- **A fix made here reaches Codex too.** Editing a book's title / authors / narrators / series now also sends the
  change to Codex with the person's own linked API key, so Codex (the source of truth) records it and its
  periodic Audiobookshelf correction doesn't undo it. If Codex isn't linked the page says so.
- **Same Codex rules everywhere in Webdex.** Edit details, Merge with another edition and Sync now all
  treat Codex alike: Edit/Merge write to Audiobookshelf **and** Codex (publisher and year too) and say
  when a change didn't reach Codex; Sync now clears the 5-minute cache so Codex's checked details show
  immediately. Description, genres and language aren't tracked by Codex and stay Audiobookshelf-only.
- Docs: `docs/SYNC_API.md` documents `/audex/meta` and the client rule (kept identical across the three repos).
- Tests: `backend/tests` (`python -m unittest discover -s tests`).

## [0.6.2] - 2026-10-07

### Added
- **Sync now (side menu).** One button that checks both services and says which
  worked: it re-reads everything from Audiobookshelf (progress, titles, authors,
  covers — on every open page, no reload), asks Audiobookshelf to re-scan its
  files for changed book info (admin accounts only; otherwise it just says so),
  and tells Codex to sync from Audiobookshelf right away instead of waiting for
  its own schedule, so reading progress shows up there now.

## [0.6.1] - 2026-10-07

### Added
- **Edit details now covers everything Audiobookshelf can hold:** description,
  publisher, year, language and genres join title, subtitle, authors, narrators,
  series, ASIN and ISBN. All of it is saved straight to Audiobookshelf, so Audex
  and Codex show the same values. (Details only Codex keeps — ratings, lists,
  goals — aren't in Audiobookshelf and stay edited in Codex.)

## [0.6.0] - 2026-10-06

### Fixed
- **An ebook and its audiobook showed up as two separate cards.** Matching
  compared only the *first-listed* author and a fuzzy whole-title score, so
  "Deverell, Travis, Shirtaloon" vs "Shirtaloon, Travis Deverell" or a title with
  an extra subtitle never matched — while near-misses like *Dune* / *Dune
  Messiah* or *Monsters 12* / *13* could. Matching now compares every author's
  name words, the title part by part (so a longer or shorter subtitle is fine),
  the volume number, and the series position; a Kindle-vs-Audible ASIN mismatch
  no longer blocks a pair. A matched pair is shown as **one book** everywhere
  (library, series, authors, narrators), with both Listen and Read.
- **Progress now carries across the two editions.** The book page, Player and
  Reader see the other edition's saved position, so a book you've listened to
  60% of opens in the Reader at ~60% (exactly, via the read-along map when one
  exists, otherwise by percentage) instead of page one, and vice versa.
- Browser tab title is now "Webdex".
- **A+ / A- never changed the text size.** Readium's font-size setting is a
  multiplier (1 = 100%, valid range 0.7–4), but the Reader handed it the
  percentage (`100`, `112.5`, `175`…); Readium silently drops an out-of-range
  value, so the buttons did nothing. The stored percentage is now converted.
- **The page-turn arrows couldn't be clicked.** The book's frame was sized
  wider than its container and spilled over the right-hand arrow, swallowing
  the click. It's now contained.
- **Reading progress only moved a chapter at a time.** The Reader's position
  list has one entry per chapter, so a book with a few long chapters sat on
  one percentage for hours — which is also all Audiobookshelf (and so Codex)
  was ever told. Progress is now worked out from where you are *inside* the
  chapter (the server sends each chapter's text length with the manifest), so
  the percentage moves page by page and that finer number is what's saved as
  `ebookProgress`.
- **"Request alignment" never showed the result.** After pressing it the page
  said "Building…" forever, because nothing checked on the job again — you only
  saw it finish after a reload. It now watches the job through to the end.
- **A failed alignment said nothing about why.** The alignment service reports
  which phase failed, what happened and what to do about it; the server dropped
  all of that. It's passed through and shown, with a Try again button.
- **Opening a book now resumes at the right place when the saved position came
  from another app.** The Audex app and Codex store their own location format,
  which the web reader can't open — it used to start at page one even though
  the saved percentage was, say, 50%. It now resumes at that percentage.

### Added
- **Edit details (on the book page).** Fix a book's title, subtitle, authors,
  narrators, series, ASIN or ISBN and it's saved **to Audiobookshelf itself**, so
  Audex and Codex see the correction too. A tick-box applies it to the other
  edition as well; giving both editions the same ASIN/ISBN keeps them one book.
- **Merge with another edition (book page).** When Audiobookshelf holds an
  ebook and its audiobook as two items and the automatic matching can't tell,
  pick the other one: its title, authors and series are set to match, and an
  ASIN/ISBN either side has is shared — all **in Audiobookshelf**, so Audex,
  Codex and Webdex (which each match from that same metadata) merge them too.
- **Hide the side menu.** A button next to the Audex logo collapses the side
  menu on every page (and a small ☰ brings it back); it remembers your choice.
- **One page / two pages.** A switch in the Reader header chooses single-page
  or two-page-spread layout (remembered per device).
- **Keyboard paging:** ← → and PageUp / PageDown, plus **Space** (forward) and
  **Shift+Space** (back). These work while focus is inside the book itself, not
  just on the page around it.
- **A bottom bar that appears when you mouse over the bottom of the Reader**
  with a progress slider you can drag or click to jump anywhere in the book,
  a **Chapters** list (current chapter highlighted) built from the book's table
  of contents, **Bookmarks**, and **Read-along**.
- **Bookmarks**, stored the way the Audex app stores them. A book with an
  audiobook edition (its own, or a paired one) keeps them in Audiobookshelf as
  a point in the audio — so they show up in the Audex app too, and the other
  way round. A book with no audiobook has no audio to hang one on, so those are
  kept by audex-web itself (on this server only; the panel says so). Add one
  with the **＋ Bookmark** button or the **B** key; tick marks on the slider show
  where they are. Jumping more than ~1.5% of the book with the slider, a chapter
  or a bookmark also drops an automatic **"Left off"** marker at the place you
  left (the newest five are kept), so an accidental jump never loses your spot.
- **Read-along in the Reader.** A Read-along button shows whether the book is
  aligned, and lets you **request alignment** with live progress (phase, percent,
  time left) and — if it fails — what went wrong and what to try. Once aligned,
  **"Follow the audiobook while it plays"** turns the page to keep up with the
  narration; turning a page yourself pauses that for a few seconds, and it can be
  switched off. (It follows by page — it doesn't highlight the sentence being
  read yet.)
- The chapter name in the Reader's header now comes from the book's table of
  contents, so it stays correct after a jump; and the "resumed from your
  listening progress" message is a brief overlay instead of a line that resized
  the book when it appeared.

## [0.5.3] - 2026-10-06

### Added
- **Full-screen reading.** A new button in the Reader header (or press **F**)
  hides the side navigation, the mobile menu button and the mini-player so the
  book gets the whole window, and also asks the browser for real fullscreen to
  hide its own toolbars. **Esc** (or the same button) brings everything back.
  Browsers that refuse fullscreen (iPhone Safari, notably) still get the
  in-app layout with the library hidden. Leaving the Reader always restores
  the normal layout.

## [0.5.2] - 2026-09-22

### Fixed
- **Local (Audiobookshelf username/password) login didn't persist when
  reached over the direct LAN IP** (http://\<host\>:8420) — the login call
  itself succeeded, but the session cookie was marked Secure (needed for
  the public HTTPS domain) and browsers silently drop Secure cookies over
  plain HTTP, so you'd land right back at the sign-in screen. The cookie
  now decides Secure per-request from the scheme actually used, so both
  the HTTPS domain and the plain-HTTP LAN address work.

## [0.5.1] - 2026-09-18

### Fixed
- The Library's "Audio + ebook" filter didn't count cross-item pairs (0.5.0)
  — a paired book showed both format icons on its card but still never
  matched this filter.

## [0.5.0] - 2026-09-18

### Added
- **Cross-item format pairing.** Audiobookshelf sometimes catalogs a book's
  audiobook and ebook as two separate library items instead of one with
  both files — previously each showed only its own format, with no way to
  toggle and inconsistent icons. Now matched using the same identity
  cascade proven in the Audex mobile app's catalog engine (ASIN → ISBN-13
  → fuzzy title+author), so a book split like this gets a real Listen/Read
  toggle, matching format icons on both library cards, and a shared
  read-along/word-align build between the two.

### Known limits
- Listening/reading progress still only reflects the item you're currently
  on — a book you've made progress on via its paired edition may show
  "Listen"/"Read" instead of "Resume listening"/"Resume reading".

## [0.4.7] - 2026-09-17

### Added
- **Sorting on Series, Authors, and Narrators** — previously always
  alphabetical with no way to change it. Series: Latest release / Name /
  Author. Authors/Narrators: Name / Latest release / Most books. Persists
  per page, like the existing grid/list toggle.
- **Library sort gained "Release date"**, alongside the existing
  Title/Author/Recently added/Duration/Progress options.

### Changed
- **Switching between listening and reading is now a primary, always-visible
  button** — a "Read" pill on the Player and a "Listen" button in the
  Reader header — instead of a small link buried below the transport
  controls that was easy to miss.

## [0.4.6] - 2026-09-17

### Fixed
- **Reader chapters rendered unstyled**, with the console showing "Refused
  to apply style ... MIME type ('text/html')" for stylesheet.css and
  page_styles.css. The manifest's `self` link (fixed for CSP in 0.4.5)
  pointed one directory too high — chapter text loads through a separately
  configured path and was unaffected, but each chapter's own relative
  references (stylesheets, images) resolve against that `self` link's
  stripped base, so they landed outside where resources are actually
  served and silently caught the SPA's catch-all page instead. Now points
  inside the resource route so both resolve to the same root.

## [0.4.5] - 2026-09-17

### Fixed
- **The Reader loaded chapter content but never showed it** — stuck on
  "Loading…" forever, right after the 0.4.4 crash fix. Our EPUB manifest's
  `self` link was a bare path (`/api/read/{id}/manifest`), not an absolute
  URL; `@readium/navigator` feeds that straight into each reading iframe's
  Content-Security-Policy as an allowed domain, and a relative value isn't
  valid there — the browser silently drops it, which starves the policy
  down to `blob:`/inline-only and leaves every chapter frame unable to
  reveal itself. The manifest endpoint now returns a proper absolute URL.
  This was very likely broken for every book, not just freshly-opened
  ones — the 0.4.4 crash just meant nobody got far enough to hit it.

## [0.4.4] - 2026-09-17

### Fixed
- **The Reader still crashed on every book with no saved reading position**
  ("Cannot read properties of undefined (reading 'locations')"), even after
  0.3.1's fix — that fix guarded our own code, but the actual crash was in
  `@readium/navigator` itself. Our EPUB manifest never advertised a Readium
  "position-list" link, so the navigator's own position list was always
  empty; its internal fallback (`this.positions[0]` when no initial locator
  is given) landed on `undefined` and crashed reading `.locations` off it —
  which is exactly what happens opening any book you haven't started yet.
  The reader now builds one locator per chapter itself whenever the
  manifest doesn't supply a position list, so the navigator always has
  something to fall back to.

## [0.4.3] - 2026-09-17

### Added
- **Playback now survives navigation.** Audio used to live and die with the
  Player page — clicking anywhere else stopped it. All playback state and
  the `<audio>` element now live above the router, so it keeps playing while
  you browse Library, Series, Authors, Narrators, or Settings.
- **Mini-player** — docked bottom-right on every page except the full Player
  view while something's playing: cover, title, author, play/pause, stop,
  and a progress bar. Tap it to jump back into the full player.
- Author, series, and narrator on the Player page are now clickable, same as
  on a book's detail page.

### Changed
- Bookmark titles now record when and on what they were made — e.g.
  "webaudex win 11 21.42 19.09" — instead of the audio position, which is
  already shown separately in the bookmark list.

## [0.4.2] - 2026-09-17

### Fixed
- **Self-update now actually swaps the container.** The updater's helper uses
  the `curlimages/curl` image, which runs as a non-root user (UID 100) that
  can't open the Docker socket (`root:docker`, mode 660) — so every Docker API
  call from the helper failed. The old `curl -s` hid this (the button silently
  did nothing); 0.4.1's error reporting surfaced it as "Update failed while
  trying to stop." The helper now runs as root (same privilege the app
  container already uses for the socket), so the stop/remove/recreate/start
  sequence completes.

## [0.4.1] - 2026-09-17

### Fixed
- **The self-update button could silently do nothing.** The new image was
  pulled inside a fire-and-forget helper with `curl -s`, which swallowed any
  pull error (private/renamed GHCR package, wrong tag, no network) — the button
  reported "Update started" and then nothing changed, with no way to tell why.
  Now the image is pulled **in-process before the swap**, so a failed pull is
  reported on the Settings page with the actual reason; the recreate helper runs
  each step with `curl -f` and records exactly which step failed; and the page
  polls after the swap and shows **"Updated to vX"** or the failing step instead
  of guessing. A wrong `UPDATE_CONTAINER_NAME` now returns a clear message too.

## [0.4.0] - 2026-09-17

### Added
- **Connect multiple Audiobookshelf servers.** Settings → "Audiobookshelf
  servers" adds any number of servers beyond the deploy-configured one, each
  with its own sign-in; the Library, Series, Authors and Narrators views then
  combine every server into one catalog (the "All libraries" default), the way
  the mobile app syncs every enabled server. The library picker can still
  narrow to a single server's library. Item/library ids from extra servers are
  namespaced internally so nothing collides; the primary server's ids and
  behaviour are unchanged.
- **Settings About panel**: the running build's release date ("last updated")
  next to its version, this version's notes, the next release's name + notes
  when an update is available, and an "Expand to full changelog" view.

### Changed
- **Codex sync** no longer leads with a paragraph — the default view is just a
  "Connected" status, with the explanation behind an ⓘ toggle.

## [0.3.2] - 2026-09-17

### Fixed
- **The library came up empty.** Two causes, both the same root: `hasEbook` was
  derived from `media.ebookFile`, which the Audiobookshelf *list* endpoint
  doesn't include (only the expanded single-item detail does). So every book
  looked audio-only — the "Audio + ebook" filter (the previous default) matched
  nothing, ebook icons never lit, and the read-along eligibility scan found
  nothing. `hasEbook` now keys off `media.ebookFormat`, which is present on the
  list response too, matching the mobile app's own detection.
- **Book detail always show both actions.** With ebook detection fixed, a book
  that has both formats now shows both **Listen** and **Read**, however you
  opened it (grid card → detail, or the player/reader's own cross-format jump).
- **Narrators showed "No narrators found."** `/narrators` only read the
  structured `narrators` array, which the list endpoint can omit in favour of
  the flat `narratorName` string — the same shape caveat Series and Authors
  already handled. Added the `narratorName` fallback.

### Added
- **Multiple libraries, combined.** The library, series, authors and narrators
  views now default to **All libraries** — one merged catalog across every book
  library on the server, the way the mobile app syncs. A per-library picker is
  still there when you have more than one.
- **A persistent search bar.** Search now lives in the shell above every browse
  page (Library / Series / Authors / Narrators) and filters each, instead of
  only existing on the Library page.
- An **Unread** quick filter (books you own but haven't started).
- Clicking the **Audex** wordmark returns to the start — Library, All libraries,
  search cleared, sort/filter back to defaults.

### Changed
- The library format filter now defaults to **"All formats"** again (see the fix
  above for why "Audio + ebook" was showing nothing).

## [0.3.1] - 2026-09-16

### Fixed
- **The Reader crashed on every book open** ("Cannot read properties of
  undefined (reading 'locations')"). The `positionChanged` listener reads a
  `nav` closure variable that isn't assigned until `new EpubNavigator(...)`
  returns — if the navigator fires that event synchronously during its own
  construction (which it does), `nav` was still `null` and the event's own
  `locator` argument can also be undefined on that first firing, so the
  fallback chain landed on `undefined` and the very next line dereferenced
  `.locations` on it. All four `.locations` access points in Reader.tsx are
  now guarded.

### Changed
- The library format filter now defaults to **"Audio + ebook"** instead of
  "All formats".

## [0.3.0] - 2026-09-16

### Added
- **Narrators** — a third browsing section alongside Series/Authors ("like
  the author": grid/list toggle, click a name for all their works). ABS has
  no Narrator entity, so no photo/bio is possible there — initials only.
- **Author bios** on the Author detail page, fetched from Audiobookshelf's
  own author record.
- **"Audio + ebook" library filter**, alongside the existing format/progress
  ones — the books eligible for read-along in one place.
- **Read-along status on library cards**: the mobile app's own 3-icon row
  (headphones/book/"W"), plus a small badge to request a build straight
  from the card for a dual-format book that doesn't have one yet.
- **Real update-check**: Settings' "Update now" only appears when there's
  an actual newer `VERSION` on the repo, with that version number and its
  changelog entry shown underneath — previously the button was always
  clickable whenever self-update was technically wired up, regardless of
  whether there was anything to update to.

### Fixed
- Authors still fell back to a book cover when Audiobookshelf had no
  headshot on file for them — direct regression against the "never a book
  cover for a person" fix from 0.2.0 (the fallback logic was shared with
  series tiles, which SHOULD show a cover, and wasn't gated by which kind
  of tile it was). Authors/narrators now show initials in that case, never
  a cover, full stop.

## [0.2.0] - 2026-09-16

### Added
- **Read-along, phase 2**: automatic cross-format carryover — opening the
  Player when you've read further than you've listened (or vice versa)
  silently resumes at the mapped position instead of requiring the manual
  "Jump to text/audio" button from phase 1.
- **Series, Authors, and a book-info page** — grouped from the library's own
  items (not a Hardcover-style fill-in of unowned volumes), each with a
  Grid/List view toggle. The book-info page shows description, narrator,
  publisher, published year, genres, ISBN/ASIN, chapters, and a clickable
  author/series line, plus "Next in series."
- **Library sorting and filtering** (title/author/recently added/duration/
  progress; all formats/audiobook/ebook/in progress).
- **Persistent sidebar** — Library/Series/Authors/Settings/Player/Reader all
  live inside one shell now instead of Settings/Player/Reader being
  standalone full-bleed pages.
- **SSO** via Authentik (OIDC), alongside the existing Audiobookshelf-
  credential sign-in.
- **Self-update** (Settings → "Update now") — pulls the latest GHCR image
  and swaps the running container in place, via a short-lived helper
  container so the app doesn't need to survive stopping itself mid-update.
- **Anonymous problem reports** (Settings → "Report a problem," plus
  automatic crash capture) — filed as GitHub issues; any book involved is
  identified only by a one-way 10-digit code, never its title. See
  `docs/ERROR_REPORTING.md`.
- CI now builds and publishes `ghcr.io/jonsjsj/audex-web` on every push to
  `main`, tagged `latest` + the `VERSION` file's version + the commit sha.

### Changed
- **Player redesigned** to match the native Android Audex app's own player
  screen: full-bleed cover hero with a scrim, scrubber with bookmark dots +
  a decorative waveform, a single filled transport button, a 4-cell utility
  strip (Speed/Sleep/Bookmark/Go To), and Chapters/Bookmarks tabs instead of
  both lists always stacked. New Go To dialog folds in "jump to where
  you're reading"; new Add Bookmark dialog; bookmark removal is now a
  two-tap "Remove" → "Remove?" instead of one click.
- Player/Reader now offer a plain "Read this book"/"Listen to this book"
  link immediately for a same-item book with both formats, rather than only
  once a read-along map exists.
- Settings no longer centers itself as a narrow floating card — sits flush
  against the sidebar like every other page.

### Fixed
- `/api/library/series` always returned empty on some Audiobookshelf
  configs — the list endpoint doesn't always return the structured series
  array `_book_summary` already had a fallback for; `/series` didn't.
- Author tiles showed a stacked-book-cover effect that visually overlapped
  the name label below it at small sizes. Replaced with a single poster
  image; authors now show a real ABS headshot when one exists, or an
  initials avatar — never a book cover standing in for a person.

## [0.1.0] - 2026-09-15

Initial phases: sign-in (SSO scaffold + Audiobookshelf credentials), the
audio player (streaming, chapters, speed, sleep timer, resume, OS media
controls, bookmarks), the ebook reader (in-house EPUB parser feeding
`@readium/navigator`, font size + position sync to ABS), Codex progress
sync, and read-along phase 1 (manual cross-format jump).
