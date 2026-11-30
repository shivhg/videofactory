# ಸುಖ ಸಂಸಾರ ಅಪಾರ್ಟ್‌ಮೆಂಟ್ಸ್ (Sukha Samsara Apartments): the world

Comedy Reels for adults, in Kannada, 40 to 60 seconds each. Started 30 November 2026 at the owner's
request: "lets make a new series for adults, lets target comedy now" ... "group of girls ... a group
of adults or aunties kitty party jokes ... gym jokes and more". Read `series/CONCEPTS.md` (adult
comedy) for what we found and what we borrow.

## The one idea

One apartment block in Bengaluru, ಸುಖ ಸಂಸಾರ ಅಪಾರ್ಟ್‌ಮೆಂಟ್ಸ್ ("Happy Family Apartments"), and the
groups who live there. Each Reel is one group, one everyday situation and one joke idea: a hook in
the first two seconds, a boast or a habit that rises in steps, a reveal, a twist, and a last line
that calls back to an earlier one, so the end sends the viewer back to the start.

## The place

The block has a clubhouse (the kitty-party room, with a long table, chairs and a window onto the
garden), a small gym inside the clubhouse, a lift, a parking lot and its WhatsApp group. Whatever an
episode shows stays true afterwards (`EPISODES.md` records it).

## The groups and the cast

**The kitty-party aunties** (built first; the kit's `aunty` builder):
Two buyers and the seller wear sarees, and Vimala a churidar, so they are not all alike (the owner,
30 Nov 2026: "1 with other dress as it monotonous like chudi or dress"). Each has her own clothes in
the kit; an episode dresses someone differently in its `script.json` "dress" (row 99).
- **ಪದ್ಮಾ (Padma)**, about fifty: shows off everything she buys. Magenta silk saree with a gold
  border woven with peacocks, pink blouse, red lipstick, a big bindi, a bun with jasmine, a gold
  necklace.
- **ಸರೋಜ (Saroja)**, about fifty: always has something better than Padma. Her own saree is orange
  with a green border (in e01 she wears the same saree as Padma: the joke); yellow blouse, plum
  lipstick, short bob, one brow up. She waves things away (the kit has no elbows yet, so no hands
  on hips).
- **ವಿಮಲಾ (Vimala)**: cheerful, "on diet", always eating something: a bonda in her hand. A green
  churidar with an orange dupatta, pink cheeks, a top knot.
- **ಶಾಂತಾ (Shanta)**: quiet and calm; sells sarees and everything else on WhatsApp, and her phone
  is always in her hand. She is from Hubballi and speaks North Karnataka Kannada in every line (row 95) (ಹೌದ್ರೀ, ಐತಿ,
  ಯವ್ವಾ, ಭಾಳ, ಮಾಡೀನಿ), which also tells the ear who is speaking. Blue saree with a white border,
  cream blouse, grey bun, gold glasses, a small bindi.
  Her line "ಒಂದೇ ಪೀಸ್ ಇದೆ" (there's only one piece) can come back in later episodes.

Later groups (not built yet): the clubhouse gym (the trainer, an uncle who comes for selfies), the
girls' flat B-404 (three young women who work in the city), and the uncles (the association
secretary who runs the WhatsApp group, the parking-spot uncle).

One fixed voice per character, in `cast.json`. Never change a voice once an episode is posted.

## The format

- The owner's ask (30 Nov 2026): every Reel has a few funny Kannada exclamations (ಯವ್ವಾ, ಅಯ್ಯಯ್ಯೋ,
  ಪಾಪ) and one or two light scolds (ಫುಲ್ ಟೋಪಿ ಹಾಕಿಸ್ಕೊಂಡೀರಿ, ಬುರುಡೆ ಬಿಡ್ಬೇಡ), some in North Karnataka
  Kannada. They flavour the one joke and never start a second one, and they are never about a body,
  caste, religion or language group.

- Tall 9:16 only (the owner: "lets make this only generate reels aspect ratio"): no wide film and no
  end card. The same file goes to Instagram Reels and YouTube Shorts. TikTok is blocked in India.
- 40 to 60 seconds. A spoken line about every two to three seconds, quicker than Minchu; a short
  pause before each punch line.
- The characters talk. No narrator.
- Kannada captions on screen for every line (many people watch with the sound off).
- Faces and captions stay in the middle of the frame, clear of what Instagram draws over a Reel:
  about the top 14 percent, the bottom 35 percent and a column on the right. Check one draft in the
  Instagram app.
- The draft is made small (480 wide); the final is 1080 by 1920 (`--scale 150 --samples 32`).

## Rules

- Our own characters only: no real people, brands or politicians.
- The joke is on a boast or a habit, never on a body, caste, religion or language group.
- Everyday spoken Bengaluru Kannada with the English words people really use (saree, designer,
  WhatsApp, stock, collection).
- Everything that is true of more than one Reel goes into the kit (`tools/blender/minchu_kit.py`):
  the aunties, the clubhouse, their gestures. An episode only says who does what when, where they
  stand and what the cameras see.
