# Tips for AI video, collected 28 Nov 2026

Sources: the two YouTube walkthroughs the owner pasted (both made with Higgsfield and Seedance 2.5),
official prompt guides from the model makers, and practitioner write-ups found by web search.
**Reddit could not be opened or searched from here**, so nothing below is quoted from a Reddit
thread. Marks: **[official]** model maker or API platform docs, **[user]** practitioner report,
**[vendor]** a tool seller's blog (treat as marketing), **[video]** the pasted YouTube transcripts.

Each tip says whether this project already does it.

## The ten that matter most for our films

1. **Assets before video.** "Garbage in equals garbage out": the clip can only be as right as the
   pictures it starts from. Lock character, location and vehicle pictures before any clip.
   [video] [user] — *We do this for stills; we lack a proper bus sheet and location sheet.*
2. **Draft at 480p, pick winners, then recreate only those sharper.** [video] [official] — *Doing.*
3. **Make several takes of a shot and keep the best moments.** Budget about three generations per
   usable shot. The same prompt gives different results each time. [video] [vendor] — *New: we
   rendered one take per shot.*
4. **Models slow down into the last frame and start slowly from the first.** Render 1–2 seconds
   more than needed and trim the slow start and the slow tail. [user] — *Confirmed by our own
   checker on 28 Nov; now built into `shots.json` as `extra_seconds` and `skip_start`.*
5. **Put a direction lock at the top of every prompt:** "travels screen-left to screen-right for
   the whole shot, never reverses". This fixed cars flipping direction in a two-car race film.
   [user] — *Added.*
6. **State the vehicle's motion in every shot it appears in, including close-ups of someone
   else,** or it sits frozen. If it cannot be made to move correctly, keep it out of frame.
   [user] — *Our rule already; the closing shot broke it and was changed.*
7. **Write "real-time motion, no slow motion" in every prompt and declare slow motion only in the
   one shot that needs it.** Avoid "slowly" and "glides". [user] [official] — *Added.*
8. **Give each background character a different action,** or they move in step like puppets.
   [video] — *Doing.*
9. **Dialogue goes in word for word,** and say "No dialogue." in silent shots or the model invents
   lines. [video] [official] — *First half doing; "No dialogue." added.*
10. **Prefer one generation over several when the action is continuous.** Continuity inside one
    generation is better than across generations. Seedance 2.5 makes a multi-shot scene of up to
    30 seconds from one prompt with character and location references. [video] [user] — *Not yet
    tried. See "Worth testing" below.*

## Continuity between clips

- Make each later still by editing the first one, so framing and light match. [official]
- Do not chain the last frame of clip 1 into clip 2, into clip 3: errors pile up by the third or
  fourth clip. Go back to master stills each time. [vendor]
- Cut on movement, and overlap the action a little so there is a choice of where to cut (repeat
  the last line or the last second of action at the start of the next take). [video] [user]
- Apparent speed is allowed to differ between a wide shot and a close shot; direction is not.
  [user]
- "Extend" continues a clip you like for a few more seconds instead of starting a new one. [video]
  [official]

## Keeping the place the same

- Make a location sheet before any shot: one wide view with nobody in it, a second view from
  about 90 degrees round, and a close-up of one landmark. [user]
- Use a three-quarter view for locations, so two sides are visible and the model does not have to
  guess the rest. [video]
- No dramatic light rays, rain or stray people in location pictures; the model copies them into
  every shot. [video]
- Draw an overhead plan and mark where each thing starts. Attach it as a "blocking reference".
  [video] [user]
- Shrink the stage when the model gets confused: keep all the action within a small area. [video]
- Turn one location picture into a short "tour" clip to get more views of the same place. [video]
- Seedance 2.5 and Wan 3.0 accept a plain grey "clay" blockout video that fixes layout, paths and
  camera. [official]
- Never use a finished scene as a reference; it copies that scene's mistakes. [user]

## Characters

- Character sheet: front full body, back full body, three-quarter face close-up, on a plain grey
  background (white bounces studio light into every shot). One face only. [video] [user]
- One picture per view is usually steadier than a collage. [official]
- A character saved with a short voice recording keeps the same voice across clips. Kling binds up
  to three voices from 5–30 seconds of audio; for Seedance, use one recording of about 30 seconds.
  [video] [official] [user]

## Prompt shape

- Order: what each reference is for, then global settings, then the timed sequence, then sound.
  [official]
- For picture-to-video, describe only motion, camera and sound, not what the picture already
  shows. [official]
- One main change per shot, with a visible end state. [official]
- Say where the camera starts, what it moves toward, and how long that takes, for every shot.
  [video]
- Wan: begin with "Generate single shot" to stop it cutting inside a clip. [official]
- Sources disagree on negatives: Kling's guide says keep them to "no subtitles, no background
  music"; Wan's guide uses short guard lines such as "No scale drift". [official]
- A text block about wheel physics did not stop a vehicle sliding in one tester's trials. A side or
  three-quarter view and a camera travelling with the vehicle helped more. [user]

## Checking

- Watch with the sound off, each shot next to its neighbours, at full speed. Five passes:
  geography, eyelines, action, camera, light. [user]
- Change one thing per retry, and decide first what kind of fault it is. [vendor]
- Regenerate only when the structure is wrong (action, direction, order). [user]
- No published automatic continuity checker was found. Ours (`tools/assess_video.py`) appears to
  be unusual.

## Sound

- Model audio differs from clip to clip. The common fix is to mute it, lay one continuous
  background sound and one piece of music under the whole film, and add voices on top. [vendor]
- Check the licence on free music tools; some free tiers are for personal use only. [vendor]

## From a third pasted walkthrough: film-quality creatures (added 28 Nov 2026)

A sponsored Higgsfield video (it advertises the website plans), so treat the claims as [vendor]
[video]. The transcript is auto-captioned and garbles model names. Useful ideas for this project:

- **Shape first, with no colour.** Make a grey clay version of a character or prop so the model
  thinks only about shape, then add surface detail in a second step. *Same idea as our grey-box
  blockout, applied to a single object.*
- **One job per reference picture, written in the prompt.** "Picture 1 is the shape, picture 2 is
  the face, pictures 3 to 6 are materials", and say which part each material goes on. Without the
  map the model guesses. *We do the first half; mapping parts is new.*
- **Take only part of a reference.** "Take only the door and the light from the second picture."
  *Useful when a location picture has things we do not want copied.*
- **The boring photo rule.** The stranger the character, the plainer its reference picture: flat
  flash, grey backdrop, hard shadow, no fog, no dramatic light, no clever angle. *Matches the grey
  background advice above.*
- **Give the video model a sheet with front, back and face.** *Loop still has no back view.*
- **Do not blockout rooms in clay.** Clay locations came out too straight and centred, "video game
  geometry". They generate locations directly as pictures. *Our test on 28 Nov did show this: the result
  followed the blockout's motion but the owner found it as plain as the blockout itself.*
- **Draft at 480p, several takes, then finalise the chosen take.** Finalising keeps the same
  camera, timing and sound. *Already our method; we do one take, they do four.*
- **Say what happens second by second, shot by shot,** including what the camera does and when it
  stays put. *Doing.*

## Code-made animation: no AI video model at all (researched 29 Nov 2026)

The owner saw a YouTube comparison of Gemini, Claude Code and Codex building animated shorts in
code, and asked to try this route because it costs almost nothing per video. Sources: that
video's transcript, web search, and the README files of four open skills on GitHub. I read the
README files only; I did not install or run any of the skills. Marks as above.

How people do it:

- **The AI writes a program that draws and moves everything; the computer renders it.** Almost all
  of them use three.js (a 3D drawing library for web pages), rendered frame by frame in a hidden
  browser, usually inside Remotion (a tool that turns web pages into video). One listed skill uses
  Blender instead. [user] [vendor]
- **Voice first.** The script is recorded as narration (Kokoro, free and local, or a paid voice),
  each word is timed, and shot lengths and captions are tied to those word times. If the voice
  changes, the edit retimes itself. [user]
- **Characters are simple on purpose:** blocky Roblox-like figures, or flat 2D characters standing
  in a 3D world. That hides the fact that nobody is sculpting or hand-animating. [user]
- **Approval gates.** The most detailed skill stops for the owner nine times: topic, script,
  character sheet, a look sheet (characters and the busiest set in real 3D), storyboard, a
  5-second preview, voice, then act by act, then the final render. Its advice: changing the style
  at the 5-second preview is cheap, later it is expensive. [user]
- **Checks in code:** every frame tested for black frames, frozen frames and cut-off text;
  loudness set to one level; frames laid side by side with reference frames. [user]
- **Things to look for in every shot:** objects passing through characters (hair through a hat, a
  steering wheel through a driver), washed-out colours, stray lines. [video]
- **Corrections are saved back into the skill** so the same note is not given twice. Our
  `PLAYBOOK.md` and `LEARNINGS.md` already do this. [video]
- **Cost and time reported by one skill author:** about 1.5 hours per 60-second video including
  reviews, and a third of a monthly Claude Pro allowance. No per-second charge. [user]

What this route gives and costs us:

- Physics and continuity are exact, because positions come from numbers. Any length costs the same.
- The look is a simple cartoon. It cannot produce the realistic film look of attempts 7 and 8.
- We already have Blender 5.3 installed and a scene script with the correct bus motion
  (`tools/blender/blockout_brake_weave_cross.py`), so the first test uses Blender, not three.js.

Open skills found (not installed): `mromidev/claude-animated-shorts`,
`codewithsiddique-04/3d-video-studio`, `playlikemen/roblox-reels-skill`,
`thuann-vn/claude-3d-animated-shorts`. Flow MCP (`GTAI-1/flow-mcp`) is a different thing: it
operates Google's Flow website and also offers local narration; its own README warns automated
use may break Google's terms.

## Worth testing next

**Seedance 2.5 on this key.** The price check on 28 Nov 2026 answered for
`bytedance/seedance-2.5/reference-to-video` and `image-to-video`: $0.1177 per second at 480p,
$0.2647 at 720p, $0.6518 at 1080p. That is about three times Wan 3.0, so a 30-second 480p draft
would be about $3.50. The test worth paying for is one 10-second generation of the bus
approaching, braking and reaching the gap as a single multi-shot scene, with the bus, Loop and the
bridge as references, to see whether one generation holds speed and geography better than our
stitched clips.

## Not found

Reddit threads; tested numbers for Kling 4.0 multi-keyframe pauses; a proven cure for characters
moving in step; advice for a hero moving at normal speed inside a slowed scene; rules for keeping
object size the same across cuts.

## Links

- Chaining clips without a stutter: https://hackernoon.com/how-to-chain-ai-video-clips-into-one-shot-without-the-hidden-stutter-at-every-cut
- Two-car race film, direction lock: https://arijiitdas.substack.com/p/overtake-how-i-directed-a-two-car
- Location reference sheet: https://hackernoon.com/ai-video-locations-keep-breaking-continuity-heres-the-reference-sheet-fix
- Blocking and screen direction: https://mikestaniforth.com/blog/ai-video-blocking-screen-direction
- Seedance 2.5 prompt tests: https://grailogic.com/articles/seedance-2-5-prompt-guide/
- Wan 3 prompt guide (Alibaba): https://help.aliyun.com/en/model-studio/wan3-video-generation-prompt-guide
- Kling 4.0 prompt guide: https://kling.ai/document-api/api/usage-guide/kling-4-0-prompt-guide.md
- Kling 4.0 keyframes (Runware): https://runware.ai/docs/models/klingai-video-4-0/guides/keyframes
- Seedance 2.5 guide (fal): https://fal.ai/learn/devs/how-to-use-seedance-2-5
- QA method for 30-second drafts: https://viblo.asia/p/something-feels-off-a-practical-qa-method-for-30-second-ai-video-drafts-oW4oenkoLml
- Sound workflow: https://www.screenweaver.ai/blog/sound-for-ai-films-workflow
