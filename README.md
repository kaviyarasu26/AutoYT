# YT · Hidden Quest

This Windows installation uses the project-local Python 3.12 environment, Node, local multilingual Whisper Small ONNX files, FFmpeg and NVIDIA NVENC. Keep the parent utilities and smple audio folders in place. No credentials are bundled.

## Connect Telegram

1. In Telegram create a bot with @BotFather and /newbot. Keep its token private.
2. Open **Setup YT.cmd** on this laptop. Paste the token into the hidden prompt. Send the bot a private message from your own account, then enter your own numeric ID as shown. Never choose an unfamiliar account.
3. Open **Start YT.cmd** once and keep the window open with the laptop awake. No Windows startup task is installed. Stop with Ctrl+C before rerunning setup.
4. In your private chat send /sampleShot for the animated Short or /sample for the full episode. Each selects the job and returns its review. /short is a compatible alias. The bot sends three thumbnails and the lower-bitrate review copy. The upload uses the full-resolution file.
5. Send a voice recording or audio file under 19 MB for a new job. Use /jobs to list projects, /open followed by a job number to switch. A separate listener acknowledges owner messages immediately while one worker handles tasks in order. /stop shuts the listener and its worker down and discards queued commands. It cannot retract a completed upload or cancel a schedule already accepted by YouTube. Restart with Start YT.cmd. Use /jobs and /retry after an interrupted render if the timeline already exists.

## Connect YouTube when ready

Enable YouTube Data API v3 and YouTube Analytics API in your Google Cloud project. Configure the consent screen with your account as a test user if required. Create an OAuth desktop client and save its downloaded JSON as YT/private/client.json. Run Setup YT.cmd again, leave Telegram blank and choose y. Verify the account and channel during sign-in. The uploader uses the authorized channel, so connect only the intended channel. Check the channel audience setting before uploading. Google project restrictions can prevent public uploads and channel eligibility can affect thumbnails.

Keep private/ on this laptop. It contains plaintext bot credentials and Google authorization files. Do not send it in chat or share the project folder. Revoke access through Google or BotFather if exposed.

## Review loop

- /help lists commands. Use /title, /description, /headline and /thumb 1 through 3. /intro 0 removes the intro. /intro 5 trims it to five seconds.
- Send 1:25 caption New English text to replace the nearest cue. Times include the intro. Send 1:25 clip reaction to use clips/reaction.mp4, or 1:25 remove clip. Clips are muted, cropped to frame and limited to four seconds. Use /clips to list choices.
- /edit makes the next audio message a voice correction. /cancel exits that mode. Try "intro 3 seconds". Supported intents are limited. For precise changes use one text request at a time. /undo swaps the previous timeline. /retry rerenders after a render error.
- Review captions, financial figures, branding and media rights. /approve CODE approves the exact review. It does not upload. Choose /publish CODE or /schedule CODE YYYY-MM-DD HH:MM in IST at least 15 minutes ahead. Suggested 7:30 pm slots are experiments. The bot uploads privately first, then sets the thumbnail and requests publication. Check YouTube Studio if an upload is interrupted before retrying.
- /report retrieves metrics. Automatic checks run roughly every ten minutes when idle. Reports start on detected public processing completion and target 1 hour, 24 hours, 48 hours, 7 days and weekly thereafter. Delays shift this cadence. Analytics can lag.
- After confirmation of public and processed status, YT removes numbered work frames, preview and temporary render files, processed WAV and last instruction audio. It retains the source, timelines, captions, thumbnails and master video. The sample source stays in the original folder.

## Scope of the first build

The sample has manually adapted English cues and custom chapter graphics. Future jobs use machine translation and basic keyword selection, so expect to correct names, numbers, tone and captions. Corrections do not train the speech model. Add only authorized MP4s to clips/ with descriptive English filenames such as stress_reaction.mp4 or salary_payday.mp4. Matching is local and approximate. No trending feed, web clip downloader, external music or general-purpose AI director is connected. The sample is a graphics-led first cut. Three covers are composed from a question in the transcript or a topic-based fallback. Use /headline for a manual override.

Run .venv\Scripts\python.exe -m unittest -v test_yt from YT for offline checks. Network calls in the tests are mocked. The sample.py and first_short.py launchers render the current job timelines. Use only before publication and back up edits first.



## Shared video workflow

/sampleShot or /sampleshot or /short selects project 1 and sends its vertical review. /sample selects the complete landscape episode and sends its review. /open sample and /open_1 select without sending. /preview sends a new review and replaces the previous approval code. /stop stops the listener and worker.

Audio uploads use local transcription. Up to 90 seconds selects portrait 1080 × 1920. Longer recordings select landscape 1920 × 1080. English question extraction, scene selection, audio cues and thumbnail layouts are deterministic rules in editorial.py, cinema.py, acting.py, soundtrack.py and shorts.py. There is no cloud LLM in this workflow. Automatically translated captions require checking, particularly ages, figures and proper names.

The two demos use reviewed English captions and editable shot lists saved in jobs/1/timeline.json and jobs/sample/timeline.json. Specifics such as the cast, example payments, budget allocations and chapter titles are job data. New uploads do not inherit the demos. Automatic jobs regenerate scene tags when captions change. Use /headline for your own hook, /covers to inspect alternate layouts and /thumb 2 to choose a cover. The full sample uses a three-second logo overlay recovered from its earlier export. It runs at the start of the narration. The old utilities folder is no longer required.

Both formats use original 112-second instrumental music at a target of -25.5 LUFS before gentle speech ducking. Repeats overlap by one bar and use equal-power crossfades. Sound effects are scheduled from the timeline. Audio is saved alongside the picture in the MP4. sound-cues.json records gain, cue timing and loop spacing. The local music sources must remain in YT.

Long-form animation is drawn on twos (15 unique animation frames per second delivered at 30 fps). Portrait animation is drawn at 30 fps. /review checks caption speed and pacing. It does not grade content quality. Check review.jpg, the final MP4 and captions. Automated tests run from YT with .venv/Scripts/python.exe -m unittest test_yt. No public upload takes place until a matching version is explicitly approved and a publish or schedule command is received.
"# AutoYT" 
