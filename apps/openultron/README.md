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

Windows 11, an NVIDIA card with 12 GB (Qwen and the speech engine together use about 11 GB), a microphone, uv, Node.js 22 or newer, Git, [Strata](https://github.com/Niko1221/Strata) with `qwen4-35b-a3b-ad-uncensored-iq2_xxs` already working, and YouTube Music installed as an app from Chrome.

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

Qwen must leave room for the speech engine. In all three lists of that file (`args`, `args_written`, `args_derived`), set `--expert-cache` to `5100` and `--vram-reserve-mib` to `1400`, and add `--conversation-cache-mib 384`. The engine then makes about 5,500 slots, and 1.2 GB or more of graphics memory stays free with everything working. `--expert-cache auto` is not good here: it measures while it loads and then takes about 1 GB too little, which makes Qwen slow on long prompts.

### Speech engine

Qwen3-ASR 1.7B runs in llama.cpp on the graphics card. Put it in `~/.openjarvis/qwen-asr/`:

1. Unpack `llama-b13918-bin-win-vulkan-x64.zip` from the [llama.cpp release b13918](https://github.com/ggml-org/llama.cpp/releases/tag/b13918) into `engine/`. SHA-256 `dc5e93ecd7edcd336acbe928159e751d36d0cfa7ccac6e27a80f2379618faebd`.
2. Download `mmproj-Qwen3-ASR-1.7B-Q8_0.gguf` and `Qwen3-ASR-1.7B-Q8_0.gguf` from [ggml-org/Qwen3-ASR-1.7B-GGUF](https://huggingface.co/ggml-org/Qwen3-ASR-1.7B-GGUF) (Apache 2.0), revision `3b2c29585c2180452ccb14d3b6b58127f352400d`. SHA-256 `24eaf9a96fa94fe36ed0c1de68d44cccdb3f2229ee614e5b1b5bab951bc37883` and `cd5f5ce9d7c9c03ff47d54d7f2726e63a39e61e3001640c5d08b6e4d3aed1e6d`.
3. Make the smaller model that Ultron uses. Nobody offers this file for download:

```sh
engine/llama-quantize.exe --allow-requantize Qwen3-ASR-1.7B-Q8_0.gguf Qwen3-ASR-1.7B-Q4_K_M.gguf Q4_K_M 10
```

Keep only the `Q4_K_M` model and the `mmproj` file in that folder: Ultron takes the models it finds there. On `windows-2` the `Q4_K_M` file has SHA-256 `98586dbed4354a8ccd70536eae44acc55dbe23ed22a418a08a3a21a683a2672d`.

Ultron's server starts this engine and stops it again. It listens on `127.0.0.1` only, on a free port, with a new random key each time. Its log is `engine.log` in the same folder.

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
ULTRON_STT_HOTWORDS=Kuching, Sarawak, Miri, Sibu, Bintulu, KL, Kuala Lumpur, Petaling Jaya, Shah Alam, Subang Jaya, Seremban, Melaka, Johor Bahru, Penang, Ipoh, Kota Kinabalu, Langkawi, AirAsia, Maybank, Siti Nurhaliza, nasi lemak, ENV file, Genting Highlands, Bukit Bintang, Batik Air, Claude, Touch and Go, Damansara
```

Gmail is optional; `windows-2` has it. Add `GMAIL_ADDRESS=` and `GMAIL_APP_PASSWORD=` to the same file. Bryan creates the [Google app password](https://myaccount.google.com/apppasswords) and pastes it in himself. From then on the file holds a real password, so never copy or save it anywhere. Restart Ultron afterwards.

The calendar is optional too; `windows-2` has it. Add `GOOGLE_CALENDAR_ICS=` with the calendar's private link to the same file. An iCloud link works as well, and may start with `webcal://`. Anyone with that link can read the calendar, so treat it like a password. To add a setting, say "open the env file", paste it, save, then say "restart yourself".

In `~/.openjarvis/config.toml`:

- `[tools] enabled = ["code_interpreter", "file_read", "shell_exec"]`, without `web_search`, so the plain chat page cannot search by itself.
- `[analytics] enabled = false`.
- `[speech]`: `backend = "qwen-asr"`, `model` = the full path of `~/.openjarvis/models/faster-whisper-small.en` with forward slashes, `device = "cpu"`, `compute_type = "int8"`, `tts_backend = "kokoro"`, `voice_id = "bm_george"`. The model and device lines are for Whisper, which hears a sentence when Qwen3-ASR cannot.

Then add the shortcuts with `./"Start Ultron.cmd" --shortcut`.

### Speech model

Since 2027-01-03 Ultron hears with Qwen3-ASR 1.7B, a speech model made from a language model, on the graphics card. Whisper `small.en` takes over by itself when the engine fails or a clip is longer than 60 seconds. With Hands-free off, Whisper `base.en` still listens for the wake word and the request then goes to the same Qwen3-ASR.

The reason: "open my calculator" came out as something else, and adding every missed word to a list is no cure. The real cause was a speech model that was too small for his accent. The bigger Whisper needed 6.5 seconds on the processor.

Bryan read the same 20 sentences on two microphones. The recordings stayed on his PC.

| Model | Logitech, no list | Logitech, names list | MC001, names list | Seconds a sentence |
|---|---|---|---|---|
| Qwen3-ASR 1.7B `Q4_K_M`, in use | 17 of 20 | 20 of 20 | 18 of 20 | 0.4 |
| Qwen3-ASR 0.6B `Q8_0` | 11 of 20 | 16 of 20 | | 0.11 |
| Whisper large-v3-turbo, on the processor | 13 of 20 | | | 6.5 |
| Whisper `small.en`, used before | 10 of 20 | 16 of 20 | 11 of 20 | 0.7 |
| Parakeet TDT 0.6B v2 (int8), on the processor | 7 of 20 | takes no list | | 0.2 |

The names list includes names from these same sentences, so "no list" is the fair comparison. New sentences will have mistakes too.

Through the running Ultron, with Voice ID and Qwen loaded:

| | Before | Now |
|---|---|---|
| Logitech, right of those Voice ID let through | 15 of 19 | 19 of 19 |
| The same after Edge's audio clean-up | 14 of 18 | 18 of 18 |
| MC001 | 11 of 20 | 18 of 20 |
| Seconds to hear a sentence | 1.5 to 1.7 | 0.7 to 1.0 |
| Hands-free off: woke for "Ultron", woke by mistake | | 7 of 7, 0 of 13 |
| From the end of a sentence to the first word, later questions in a chat (9) | 3.0 s | 2.4 s |
| The same, first question in a chat (3, very uneven) | 4.2 s | 5.0 s |
| First word after a new prompt of 7,000 tokens | 7.3 s | 3.4 s |
| How fast Qwen writes, in a normal exchange | 99 pieces a second | 78 pieces a second |
| The same, while it also hears and speaks | 30 to 33 | 14 to 20 |
| Lowest free graphics memory | 1.5 GB | 1.2 GB |
| Lowest free RAM | 0.4 GB | 0.2 GB |

These times change from run to run. Read them as "about as fast as before", not as a speed-up of Qwen.

- The sound part of the speech model runs on the processor. On the graphics card it takes 0.14 seconds instead of 0.4, but it needs 1 GB more there. With that, Qwen needed 19 seconds for the first word of a 7,000-token prompt.

- Voice ID refused 1 of 20 on the Logitech and 2 of 20 after Edge's clean-up. That is separate from the speech model and has not changed.
- Silence and noise give no words. 55 seconds of speech came out complete. A 62-second clip went to Whisper. When the engine was killed on purpose, the next sentence took 4 to 5 seconds and the engine was back.
- `ULTRON_STT_HOTWORDS` is for names of people and places only. Everyday words do not need to be on it.
- To go back: set `backend = "faster-whisper"` in `config.toml`, copy `~/.openjarvis/qwen-asr/strata-ultron.before-asr.json` over `~/.openjarvis/strata-ultron.json`, and turn Ultron off and on.
- Tested earlier and not used: distil-large-v3.5 (not downloaded; as slow as turbo on this processor, by estimate), Malaysian Whisper large-v3-turbo v3 (sometimes turned English into Malay), and repairing misheard words from the text by spelling, by sound or with Qwen.
- Ultron also opens "my calculator" at once, without asking the model.
- For Whisper: `small.en`'s `model.bin` has SHA-256 `62b2a45b05ee59acb4a5341b33ee35e041395d378d418a18acfe4c9e768ee37a`. With a names list it forbids repeats and tries only once, because a long list once made it repeat itself for 43 seconds. Larger Whisper models need the full 30-second window.

### Microphone

1. Use a microphone that hears you loudly. On `windows-2` that is the Logitech C270 webcam, at 100% in Windows, with camera access switched off in Windows. The standing microphone MC001 was ten times as quiet, and the one built into the EDIFIER MG250 speakers turns quiet sound into silence.
2. Choose it by name in Ultron's tray menu. The window and the background listener then use the same one. Do not leave it on the Windows default: plugging in another device changes that default.
3. If Windows shows the microphone but Ultron hears nothing, check the mute button and volume knob on the microphone itself.
4. Type "learn my voice" in the window and read the three sentences on that microphone. Do it again after changing microphones, or Voice ID can refuse short answers such as "yes, go ahead". On the Logitech this was done on 2027-01-03.

## Daily use

- Open **Ultron** from the desktop. It loads Qwen by itself; the Strata app can stay closed.
- `Toggle Ultron.cmd` in the OpenUltron folder turns Ultron and Qwen 4 on, or both off if either one is running. Closing the Ultron window stops neither. For a Desktop icon, make a shortcut to this file.
- Before a game, use `Toggle Ultron.cmd`: it frees all the graphics memory. `Stop Qwen.cmd` frees only the part that Qwen uses; the speech engine keeps about 1.2 GB while Ultron is on.
- A Strata app update closes the Qwen that Ultron uses. Unload any model in the Strata app, then turn Ultron off and on with the toggle. Qwen must load before the speech engine, or it can take too little graphics memory.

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

Related tests: `tests/speech/test_qwen_asr.py`, `tests/test_unclear_word.py`, `tests/test_web_search_ask.py`, `tests/test_youtube_music.py`, `tests/test_microphone.py`, `tests/test_desktop_hearing.py`, `tests/test_out_of_steps.py`, `tests/test_yes_goes_on.py`, `tests/test_flights.py`, `tests/test_flight_sellers.py`, `tests/speech/test_faster_whisper.py`, `tests/server/test_brain_error_reporting.py` and `frontend/src/lib/mic.test.ts`.

## Known limits

- Tested only a little with Bryan's real voice. On 2026-12-31 the window answered six spoken requests in a row, including the time. It misheard some words: "PC to sleep" became "PC to stop" and "busy to sleep". That was with Whisper.
- Whisper wrote his "Ultron" as "Electron", "I'll try" or "Hold on" nine times out of nine. Both listeners now get an example sentence with the name first. With such an example it was right nine times out of nine, but that example held the very sentence he said. In generated speech, "Electron" can now be heard as "Ultron".
- Qwen3-ASR was tested with his recordings played through the running Ultron, not yet with live speech.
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
- The first answer after a start can take more than 9 seconds. Later ones start in about 1 to 3 seconds. With Ultron on, nearly all of the 16 GB of memory on `windows-2` is in use. Closing other programs helps.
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
