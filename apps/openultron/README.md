# OpenUltron: the setup to use

This is the OpenUltron setup Bryan wants on every PC: a voice assistant that thinks, listens and speaks on the PC itself. It replaces the December 22-23 setup on `windows-local` (cloud models through OmniRoute), which had repeated voice, listening and restart problems. Do not copy that one.

- **Program:** [OpenUltron](https://github.com/codeWithNitish01/OpenUltron/tree/881ddba9c5fd29bb017a0e80c9a455c2aa47b849) main at `881ddba9` (Apache-2.0). On 2026-12-31 this was the newest version; the latest release was v1.1.0.
- **Changes:** [openultron.patch](openultron.patch), our own changes to that exact version.
- **In use on:** `windows-2` since 2026-12-30.

## What it must do

| Bryan says | Ultron does |
|---|---|
| Anything | Answers with Qwen 4 in Strata on this PC, in the British voice George (Kokoro `bm_george`) |
| "Search the web for…", "look up…", "google…" | Searches |
| A question that needs current facts | Asks "Shall I search the web?" and searches only after a yes; at most three searches per answer |
| "News" | Reads five Malaysian headlines, then three world ones, without asking first |
| Morning brief "with the news" | Uses Malaysian headlines; the automatic brief has no news |
| "Play music", a song, artist, album or style | Plays it in the YouTube Music app, never Spotify; "play music" resumes paused music first |
| One unclear word ("Online"), or a window word alone ("Close", "Enter") | Asks "What would you like, sir?" and touches nothing |
| "Pause", "louder", "quieter", "next", "previous", "mute", "lock" | Does it at once |
| "Read my email" | Reads the start of the newest unread emails and leaves them unread; sends a draft only after a yes |
| "Do I have any plans?" | Reads his calendar, read only |
| "Find me the cheapest flight from Kuching to Kuala Lumpur in January" | Searches FlightsFinder in its own Edge window, presses every comparison tab, compares the listed prices, and then opens the sellers of the cheapest ones to see whether they still have the flight, in one to three minutes. Several windows open on the screen meanwhile; books nothing |
| Yes to a step it asked about | Does the step and goes on with the request. The window also shows **Yes, do it** and **Cancel** buttons |
| "Open the env file" | Opens its settings file, `cloud-keys.env`; never searches for that file, and never looks at the screen while it is showing |
| "Ultron", and nothing else | Answers "Yes, sir?" and listens for 30 seconds without the name |
| "Continue", after it could not finish | Takes up the same request again |
| "Stop" | Only stops media |
| "Cancel" | Does nothing |
| Anything said or typed in the window | Uses that same brain and all the rules above; Settings, Brain shows only "Qwen on this PC (private)" |

It must also stay reachable from this PC only, need no online AI account, and not start at sign-in.

## What it needs

Windows 11, an NVIDIA card with 12 GB (Qwen uses about 10 GB while loaded), a microphone, uv, Node.js 22 or newer, Git, [Strata](https://github.com/Niko1221/Strata) with `qwen4-35b-a3b-ad-uncensored-iq2_xxs` already working, and YouTube Music installed as an app from Chrome.

Ask Bryan before each program install, as the global rules say. Versions that worked: Rust 1.89.0 (MSVC, through rustup 1.29.3), Windows SDK 10.0.26100 with only its C++ parts, Python 3.12.16. The Rust build also needs the Visual Studio C++ build tools.

## Install

Run these in Git Bash.

```sh
git clone https://github.com/codeWithNitish01/OpenUltron.git ~/OpenUltron
cd ~/OpenUltron
git switch -c local/offline-george 881ddba9c5fd29bb017a0e80c9a455c2aa47b849
git apply --index ~/Documents/dev-workspace/apps/openultron/openultron.patch
git commit -m "Bryan's OpenUltron setup"

uv sync --locked --python 3.12 --extra desktop --extra voice --extra ultron-desktop --extra browser --group desktop-native
uv pip install --python .venv/Scripts/python.exe "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"

export HF_HUB_DISABLE_XET=1
.venv/Scripts/hf.exe download hexgrad/Kokoro-82M config.json kokoro-v1_0.pth voices/bm_george.pt voices/hm_omega.pt
.venv/Scripts/hf.exe download Systran/faster-whisper-base.en
.venv/Scripts/hf.exe download Systran/faster-whisper-small.en --revision d1d751a5f8271d482d14ca55d9e2deeebbae577f --local-dir ~/.openjarvis/models/faster-whisper-small.en

cd frontend && npx -y npm@11.19.0 ci --ignore-scripts && cd ..
.venv/Scripts/python.exe -m ultron.cli init --engine llamacpp --host http://127.0.0.1:8080 --no-download --no-analytics --no-scan --force
```

The spaCy file matters: without it, George cannot speak. In the old setup, the missing file also crashed the server.

### Strata

Copy the working run configuration of the Qwen model to `~/.openjarvis/strata-ultron.json`. In the copy, set the address to `127.0.0.1`, the port to `8080`, no key, and a context of 32768. Then:

```sh
"$LOCALAPPDATA/Programs/Strata/control/bin/strata.cmd" profile create ultron --from-config "$USERPROFILE/.openjarvis/strata-ultron.json"
```

### Settings

`~/.openjarvis/cloud-keys.env`. There is no real key in it; Ultron only wants the line to exist:

```ini
ULTRON_PROVIDER=custom
ULTRON_API_BASE=http://127.0.0.1:8080/v1
ULTRON_API_KEY=local
ULTRON_BRAIN_MODEL=qwen4-35b-a3b-ad-uncensored-iq2_xxs
ULTRON_PILOT_MODEL=qwen4-35b-a3b-ad-uncensored-iq2_xxs
ULTRON_VOICE=bm_george
ULTRON_FX=0
ULTRON_STT_LANGUAGE=en
HF_HUB_OFFLINE=1
ULTRON_WEB_SEARCH=ask
ULTRON_STT_HOTWORDS=Kuching, Sarawak, Miri, Sibu, Bintulu, KL, Kuala Lumpur, Petaling Jaya, Shah Alam, Subang Jaya, Seremban, Melaka, Johor Bahru, Penang, Ipoh, Kota Kinabalu, Langkawi, AirAsia, Maybank, Siti Nurhaliza, nasi lemak, ENV file, Genting Highlands, Bukit Bintang, Batik Air, Claude, Touch and Go, Damansara, calculator, Chrome, Notepad, Settings, File Explorer, YouTube Music, volume, screenshot
```

Gmail is optional; `windows-2` has it. Add `GMAIL_ADDRESS=` and `GMAIL_APP_PASSWORD=` to the same file. Bryan creates the [Google app password](https://myaccount.google.com/apppasswords) and pastes it in himself. From then on the file holds a real password, so never copy or save it anywhere. Restart Ultron afterwards.

The calendar is optional too; `windows-2` has it. Add `GOOGLE_CALENDAR_ICS=` with the calendar's private link to the same file. An iCloud link works as well, and may start with `webcal://`. Anyone with that link can read the calendar, so treat it like a password. To add a setting, say "open the env file", paste it, save, then say "restart yourself".

In `~/.openjarvis/config.toml`:

- `[tools] enabled = ["code_interpreter", "file_read", "shell_exec"]`, without `web_search`, so the plain chat page cannot search by itself.
- `[analytics] enabled = false`.
- `[speech]`: `backend = "faster-whisper"`, `model` = the full path of `~/.openjarvis/models/faster-whisper-small.en` with forward slashes, `device = "cpu"`, `compute_type = "int8"`, `tts_backend = "kokoro"`, `voice_id = "bm_george"`.

Then add the shortcuts with `./"Start Ultron.cmd" --shortcut`.

### Speech model

Bryan chose to test five models on 2026-12-31. The window now uses Whisper `small.en`. Its `model.bin` has SHA-256 `62b2a45b05ee59acb4a5341b33ee35e041395d378d418a18acfe4c9e768ee37a`. The background listener (Hands-free off) uses `base.en` for the wake word only, and sends the request to the same `small.en`. `ULTRON_DESKTOP_STT=base.en` in `cloud-keys.env` and a restart bring the old way back.

70 generated sentences were used, 28 of them fast and noisy. Nobody in them has a Malaysian accent, so this is not proof for Bryan's own voice.

| Model | Exactly right | Seconds a sentence | Note |
|---|---|---|---|
| Whisper `small.en` with the names list | 55 of 70 | 0.5 | In use. In its final form 65 of 67, with every tested name on the list |
| Whisper `small.en` | 47 of 70 | 0.7 | |
| Parakeet TDT 0.6B v2 (int8) | 41 of 70 | 0.13 | Fastest, but takes no names list |
| Whisper large-v3-turbo | 26 of 40 | 1.6 or more | 2.2 GB of memory; the other models had 20 to 29 of the same 40 |
| Malaysian Whisper large-v3-turbo v3 | 25 of 40 | 1.7 or more | Sometimes turned English into Malay |
| Whisper `base.en`, used before | 20 of 40 | 0.75 | |

On 2027-01-03 Bryan read 20 sentences for a test, on the MC001. The recordings stayed on his PC.

| Model | Exactly right | Words wrong | Seconds a sentence (Ultron off) | Listed names | Other names |
|---|---|---|---|---|---|
| Whisper `small.en` | 10 of 20 | 15% | 0.7 | 7 of 9 | 1 of 6 |
| Whisper large-v3-turbo | 12 of 20 | 12% | 6.7 | 8 of 9 | 2 of 6 |
| Whisper `base.en` | 7 of 20 | 30% | 0.7 | 5 of 9 | 1 of 6 |
| Parakeet TDT 0.6B v2 (int8) | 3 of 20 | 28% | 0.2 | 2 of 9 | 1 of 6 |

- With Qwen loaded, a request with Hands-free off takes about 1.4 seconds to hear instead of 0.65.
- distil-large-v3.5 was not downloaded. Its encoder is as large as turbo's, so it should also take several seconds on this processor. That is an estimate.
- He then read the same sentences on the Logitech C270 webcam's microphone, about ten times as loud. `small.en` got 12 of 20 (11% of the words wrong), and 16 of 20 (4%) with six more names on the list: Genting Highlands, Bukit Bintang, Batik Air, Claude, Touch and Go, Damansara. Those names came from the test itself, so this shows what a listed name gains, not what to expect from new sentences.
- On the MC001 that longer list once made it repeat itself for 43 seconds. With a names list, Ultron now forbids repeats and tries only once.
- `ULTRON_STT_HOTWORDS` is the names list. Add names that Ultron keeps getting wrong. A name that is not on it is often wrong: 0 of 10 in the test.
- On 2027-01-03 "open my calculator", said live, was misheard. Eight PC words were added to the list. On his 40 recorded sentences the total did not change (27 of 40), but the one failed "calculator" came out right. Ultron also opens "my calculator" at once now, without asking the model.
- Two ways to repair a misheard app name from the text were tested and dropped: matching by spelling and sound could not tell "calendar" from "calculator", and Qwen answered "none" for the real failures.
- Larger models need the full 30-second window, or they repeat themselves. That is why only the `.en` models listen to the clip alone.

### Microphone

1. Use a microphone that hears you loudly. On `windows-2` that is the Logitech C270 webcam, at 100% in Windows, with camera access switched off in Windows. The standing microphone MC001 was ten times as quiet, and the one built into the EDIFIER MG250 speakers turns quiet sound into silence.
2. Choose it by name in Ultron's tray menu. The window and the background listener then use the same one. Do not leave it on the Windows default: plugging in another device changes that default.
3. If Windows shows the microphone but Ultron hears nothing, check the mute button and volume knob on the microphone itself.
4. Type "learn my voice" in the window and read the three sentences on that microphone. Do it again after changing microphones, or Voice ID can refuse short answers such as "yes, go ahead". On the Logitech this still has to be done.

## Daily use

- Open **Ultron** from the desktop. It loads Qwen by itself; the Strata app can stay closed.
- `Toggle Ultron.cmd` in the OpenUltron folder turns Ultron and Qwen 4 on, or both off if either one is running. Closing the Ultron window stops neither. For a Desktop icon, make a shortcut to this file.
- `Stop Qwen.cmd` in the OpenUltron folder frees the graphics memory, for example before a game.
- A Strata app update closes the Qwen that Ultron uses. Unload any model in the Strata app, then open Ultron again.

## Check it

Do this in the Ultron window itself, by voice or typed. Asking the server directly does not test the window's own settings.

1. `"Hi"` gets a greeting, not a "model not found" error.
2. `"Online."` gets "What would you like, sir?" and nothing on the screen changes.
3. `"What's the price of Bitcoin right now?"` gets the offer to search, and "yes" searches.
4. `"News"` starts with "In Malaysia:".
5. `"Play Yellow by Coldplay"` starts in YouTube Music.
6. "Ultron, what time is it?" by voice, with Hands-free on and then off, gets an answer.
7. "Do I have any plans?" answers from the calendar.
8. "Open the env file" opens the settings file. With it open, "What is on my screen?" is refused.
9. "Find me the cheapest flight from Kuching to Kuala Lumpur in January" opens Ultron's own Edge window, goes through the FlightsFinder tabs, skips what its seller has sold out, and names the cheapest flight that the seller still has, or says why it could not check.
10. When Ultron asks before a step, the window shows **Yes, do it** and **Cancel**.
11. Ports 8000, 8080 and 5173 listen on `127.0.0.1` only.

Related tests: `tests/test_unclear_word.py`, `tests/test_web_search_ask.py`, `tests/test_youtube_music.py`, `tests/test_microphone.py`, `tests/test_desktop_hearing.py`, `tests/test_out_of_steps.py`, `tests/test_yes_goes_on.py`, `tests/test_flights.py`, `tests/test_flight_sellers.py`, `tests/speech/test_faster_whisper.py`, `tests/server/test_brain_error_reporting.py` and `frontend/src/lib/mic.test.ts`.

## Known limits

- Tested only a little with Bryan's real voice. On 2026-12-31 the window answered six spoken requests in a row, including the time. It misheard some words: "PC to sleep" became "PC to stop" and "busy to sleep". The background listener (Hands-free off) has not been tested with his voice since the fix.
- Whisper wrote his "Ultron" as "Electron", "I'll try" or "Hold on" nine times out of nine. Both listeners now get an example sentence with the name first. With such an example it was right nine times out of nine, but that example held the very sentence he said. In generated speech, "Electron" can now be heard as "Ultron".
- Hearing was tested with his recordings played through the real code, not with live speech since the change.
- A spoken "yes" alone is not accepted: it is too short for Voice ID to know who said it, and a yes can press Enter or send mail. Say "yes, please, Ultron", type it, or click **Yes, do it**. Until 2027-01-01 the window cut off everything before a closing "Ultron", so those words did not work.
- Going on with a request after a yes was tested with made-up replies only. In the live test the step was cancelled, and flights no longer need a yes.
- Flights: for a month, FlightsFinder's price calendar picks the three cheapest days. Those are estimates up to four days old, so another day can still be cheaper. The tabs inside its page (KAYAK, Skyscanner, Kiwi, Jetradar) are read for all three days; momondo, Google Flights, Cheapflights and Skiplagged only for the best one.
- Flights: each price is the site's own "Cheapest" figure for the right route and day. Economy, one adult, one way; bags can cost extra. A return trip, or a place outside its short airport list, only opens Google Flights.
- Flights, the seller check: from the cheapest up, Ultron presses the flight, then the cheapest seller if the site asks which one, and only reads the page that opens. "Still has it" means that the seller's page showed the right departure time and a price for some seconds; it is no promise. "Sold out" needs the seller's own words. Anything else is said as "could not check". It starts no new check after 90 seconds, and it does not try a site's second seller for the same flight.
- Flights, sellers that cannot be checked: Booking.com says "not available" for every flight that Ultron opened on four dates, also for a dearer offer, so that proves nothing. Batik Air's own site shows a robot check, and Traveloka shows an empty page. Ultron does not work around that; after the last two it leaves that comparison site's seller alone for an hour. Skiplagged only lists other sellers. On 2027-01-01 Traveloka restricted the network for a while after many test visits. Open those flights yourself to be sure.
- Flights, an example from 2027-01-01 for 19 January: Skiplagged listed RM 203, but its own sellers started at RM 219. momondo's RM 205 and Cheapflights' RM 218 led to Booking.com, so they could not be checked. Kiwi.com's booking page showed RM 238.
- Flights: Google Flights mostly answers Ultron's browser with "Something went wrong". Ultron presses its Reload button once, then says so and goes on. momondo and Cheapflights get up to 25 seconds to finish, because their prices still fall while they search; Ultron says which sites had not finished. A site that asks whether you are a person is skipped.
- Pilot mode works in the window that is in front. Asked to search the web while the Claude app was in front, it typed the address there. It still asks before it presses Enter in a text box.
- If Ultron does not react, look in `~/.openjarvis/desktop-services.log` for "Voice ID score" (it did not accept the voice) or "No words" (it heard only noise).
- That log also holds the first words of what each tool returned, including emails and calendar entries. It stays on the PC, but do not share it.
- The first answer after a start can take more than 9 seconds. Later ones start in about 1 to 3 seconds. With Qwen loaded, 15 of the 16 GB of memory on `windows-2` is in use.
- Weather needs a city. Say "remember I live in …" once.
- Ultron can read the morning brief twice in one answer. Not fixed.
- A hard request can still end unfinished. Ultron then says what stopped it, and "continue" tries again.
- Two or more misheard words still reach Qwen, which can guess wrong.
- Finding a song uses YouTube Music's own web search, which is not an official service. If it changes, Ultron opens the search page instead.
- Without a search, answers come from Qwen's memory and can be out of date.
- Ultron can only read the calendar, not add to it. Telegram is not connected. The phone apps are not installed.
- Sending an email has not been tested.
- If the window fails on a missing `lightningcss` package, run the `npm ci` line again. npm skips failed optional downloads without an error.

## Updating

The patch fits `881ddba9` only. For a newer OpenUltron, check what changed first, apply the patch with `git apply --3way`, run the tests, then save the new patch and version here.
