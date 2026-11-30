"""Sukha Samsara Apartments, episode 1, "ಒಂದೇ ಪೀಸ್" (Only one piece): the kitty party in the clubhouse. Only the story is
here: where the aunties stand, who does what on which line, and what the cameras see. The frame (the command line, the
timeline, the tall shape, the voices, events.json, rendering) is the kit's Episode; the people, gestures, gaze, eyes,
walking and the hand guard are the kit's too (FACTORY.md, "Writing scene.py").

  Blender -b -P scene.py -- --stills DIR [--at 12.5,30.1]       one picture per shot (the look sheet)
  Blender -b -P scene.py -- --frames DIR [--from 1 --to 300]    numbered frames (tools/factory.py joins them)
  options: --scale 67 (percent of 720x1280)  --samples 16       (always tall: the series makes only Reels)

The room: the kit's clubhouse, cameras looking toward +Y at its back wall, which has no window here (its frame came
behind Shanta's or Vimala's head in some shot whatever its place). The tea table stands behind Shanta, who is on the
left with her phone (left hand) and a cup of tea (right hand); Padma faces her from the right; Vimala eats bondas by
the chairs, far back past Shanta's right shoulder (with a phone or a cup in front of her, it read as hers); Saroja waits
at the back on the right,
in the same saree as Padma (script.json "dress"), until she sweeps in beside Padma. At the end the two rush at Shanta's
phone, side by side as seen past Shanta's shoulder, and the last shot holds all three as Shanta turns to us.
Every camera stays on the front side of the line between Shanta and the two buyers, so who looks which way never flips
across a cut. People turn on the spot only with both feet down (before or after a walk), so a planted foot never
slides; check_scene.py measures it, and that whoever speaks shows her face.
"""
import math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools", "blender")))
import minchu_kit as K

ep = K.Episode(__file__)
FPS, NF, VO, S, lerp, turn_between, cheat, on = ep.fps, ep.nf, ep.voices, K.smooth, K.lerp, K.turn_between, K.cheat, K.on
L, B = {lid: ep.line(lid) for lid in ep.tl["lines"]}, ep.beats

# ---- the place and the cast --------------------------------------------------------------------------------------
room = K.clubhouse_set(table=(-0.6, 2.95), window_x=None,        # the table behind Shanta; no window;
                       balloons=((-5.4, 3.85), (5.0, 3.85)))     # the balloons up by the ceiling, over every close-up
SH, PA, VI = (-0.90, 0.90), (1.00, 1.10), (-3.75, 2.15)          # Shanta and Padma face each other across the room; Vimala
                                                                 # by the chairs, far back on Shanta's right: in Shanta's shots she
                                                                 # is clear of her head, the phone is clear of her, and the cup is
                                                                 # seen below her feet (check_scene.py: held things)
SA0, SA1 = (1.60, 2.90), (2.15, 1.10)                            # Saroja at the back (seen past Padma in the first shot), then beside
                                                                 # her, level with her, so both faces show in a two-shot
PA2, SA2 = (-0.15, 0.97), (0.60, 1.04)                           # where the rush ends: in a line at Shanta's phone side, each
                                                                 # farther back than the last, so past Shanta's shoulder both faces
                                                                 # show side by side; 0.75 m apart, no swinging hand meets the other
WHO = ("padma", "saroja", "vimala", "shanta")
R, P = {}, {}
for n, at in zip(WHO, (PA, SA0, VI, SH)): R[n], P[n] = ep.build(n, (at[0], at[1], 0.0))
cup = K.hold(P["shanta"], -1, K.cup("shanta_cup", P["shanta"]["hand-1"], (0.0, -0.13, -0.04)), level=True)
PHONE = P["shanta"]["phone"]
HZ = {n: K.where(P[n]["head"]).z for n in WHO}                   # head heights, standing
EVERYONE = [P[n] for n in WHO]
K.sky_and_sun(samples=ep.samples)

# headings: whom each one turns to, kept open to the cameras (K.cheat); the two buyers stand in a V open to us
hP0, hP1, hP2, hP3 = cheat(PA, SH, 0.55), cheat(PA, SA1, 0.65), cheat(PA, SA1, 0.8), cheat(PA, SH, 0.5)
hR0, hR1, hR2, hR3 = cheat(SA0, PA, 0.25), cheat(SA1, PA, 0.65), cheat(SA1, PA, 0.8), cheat(SA1, SH, 0.45)
hS0, hV0 = cheat(SH, PA, 0.45), cheat(VI, ((SH[0] + PA[0]) / 2, (SH[1] + PA[1]) / 2), 0.35)
R["shanta"].rotation_euler.z = hS0; PHONE_AT = {}                # where her phone is when she shows it, and reads it,
for k, g in (("show", ("hold_up", 1.0, 1)), ("read", ("hold_up", 0.75, 1)), ("high", ("hold_high", 1.0, 1))):   # so the shots that need it keep it in
    K.arms(P["shanta"], 0.0, g); PHONE_AT[k] = K.where(PHONE)
REACH = {                                                        # the hands of the gestures a shot must show (K.reach)
    "padma_shows": K.reach(P["padma"], PA, hP0, ("present", 1.0, 1)),
    "padma_six": K.reach(P["padma"], PA, hP0, ("present", 1.0, 1)),
    "saroja_in": K.reach(P["saroja"], SA1, hR1, ("present", 1.0, 1)),
    "saroja_special": K.reach(P["saroja"], SA1, hR1, ("present", 1.0, 1)) + K.reach(P["saroja"], SA1, hR1, ("explain", 1.0, 1)),
    "shanta_sips": K.reach(P["shanta"], SH, hS0, ("hand_to_mouth", 0.9, -1)),
    "saroja_cheated": K.reach(P["saroja"], SA1, hR3, ("shrug", 0.9))}

# ---- when things happen (all from the timeline) ------------------------------------------------------------------
END0 = B["hundred_more"][0]
RW0, RW1 = L["L5"][0] - 1.8, L["L5"][0] + 0.1                    # Saroja sweeps in: off while the camera is on Shanta, there as she speaks
PT0, PT1 = B["one_better"][0] + 0.1, B["one_better"][0] + 1.1    # Padma turns to her
LOOK0, LOOK1, LOOK2 = L["L7"][0] + 0.45, L["L7"][0] + 1.15, L["L7"][1] + 0.1   # Padma: Saroja's border, then her own
SHOCK0, SHOCK1 = L["L8"][0] + 0.1, L["L8"][1] + 0.6              # "ಅಯ್ಯಯ್ಯೋ! ಒಂದೇ ಸೀರೆ!", begun after the cut before it
SIP0, SIP1 = B["supplier"][0] - 0.45, L["L9"][0] + 0.15          # Shanta sips her tea before she answers
TURN0, TURN1 = L["L9"][1] - 0.9, L["L9"][1] + 0.45               # both turn slowly to her as she finishes
RUSH0 = L["L14"][1] + 0.3                                        # "ಒಂದೇ ಪೀಸ್ ಐತಿ": they turn, then rush to her phone
PW1, SW1 = RUSH0 + 1.2, RUSH0 + 1.35                            # both there, and reaching, before the last cut
LS0 = L["L6a"][0] + 1.55                                          # Shanta looks from one saree to the other
p11 = VO.pieces("L11")                                           # "ಹೌದ್ರೀ ಪದ್ಮಾ ಮೇಡಂ..." / "ಬರೀ ಒಂಬೈನೂರು ರೂಪಾಯಿ ನೋಡ್ರೀ."
p5 = VO.pieces("L5")                                             # "ಅಷ್ಟೇನಾ?..." / "ಪದ್ಮಾ, ನಂದು ಹತ್ತು ಸಾವಿರ!"
assert len(p5) == 2 and len(p11) == 2, "L5 and L11 are spoken in two parts (their '...'); record them again"
assert RW1 < PT1 + 0.5 and LOOK2 < SHOCK0 + 0.3 and SIP1 < L["L9"][0] + 0.3 and SW1 < END0 + 0.2, "the story no longer fits the timeline"

def head(n): return Vector((R[n].location.x, R[n].location.y, HZ[n]))
def waist(n): return Vector((R[n].location.x, R[n].location.y, 0.95))
def hem(n): return Vector((R[n].location.x, R[n].location.y, 0.15))   # her hem, where the border goes round

def pose(t):
    """Put everything where it is at time t (seconds)."""
    heads = {n: head(n) for n in WHO}
    # where each stands and which way she faces (turns only with both feet down)
    feet_p, run_p = K.walk_between(P["padma"], PA, PA2, t, RUSH0, PW1)
    hp = turn_between(hP0, hP1, S(t, PT0, PT1)); hp = turn_between(hp, hP2, S(t, SHOCK0 - 0.1, SHOCK0 + 0.5))
    hp = turn_between(hp, hP3, S(t, TURN0, TURN1)); hp = turn_between(hp, K.turn_to(PA, PA2), S(t, RUSH0 - 0.3, RUSH0))
    R["padma"].rotation_euler.z = turn_between(hp, cheat(PA2, SH, 0.15), S(t, PW1, PW1 + 0.4))
    if t < (RW1 + RUSH0) / 2: feet_s, run_s = K.walk_between(P["saroja"], SA0, SA1, t, RW0, RW1)
    else: feet_s, run_s = K.walk_between(P["saroja"], SA1, SA2, t, RUSH0, SW1)
    hs = turn_between(hR0, K.turn_to(SA0, SA1), S(t, RW0 - 0.4, RW0)); hs = turn_between(hs, hR1, S(t, RW1, RW1 + 0.5))
    hs = turn_between(hs, hR2, S(t, SHOCK0 - 0.1, SHOCK0 + 0.5)); hs = turn_between(hs, hR3, S(t, TURN0, TURN1))
    hs = turn_between(hs, K.turn_to(SA1, SA2), S(t, RUSH0 - 0.3, RUSH0))
    R["saroja"].rotation_euler.z = turn_between(hs, cheat(SA2, SH, 0.1), S(t, SW1, SW1 + 0.25))
    R["shanta"].rotation_euler.z = hS0                           # she stays square to them: at the end only her head and eyes
                                                                 # come to us (turning her body swung the phone into Padma's hand)
    R["vimala"].rotation_euler.z = hV0
    shock = on(t, SHOCK0, SHOCK1)
    shock_arms = on(t, SHOCK0, L["L8"][1] - 0.25, 0.4, 0.5)      # hands to their faces, down again before the cut (a hand
                                                                 # still up came past the next shot's camera: row 113)

    # Shanta: tea in her right hand, phone in her left, each carried its own way (the kit's hold()); calm, straight-faced
    S_ = P["shanta"]; o, w = VO(t, "shanta")
    sip = on(t, SIP0, SIP1, 0.5, 0.5)
    show = max(on(t, p11[1][0] - 0.1, p11[1][1] + 0.2), on(t, L["L14"][0] - 0.15, RUSH0))   # holds the phone up: "ನೋಡ್ರೀ", "ಒಂದೇ ಪೀಸ್"
    read = on(t, L["L13"][0] - 0.35, L["L14"][0] - 0.1)                                      # looks at her phone
    high = S(t, RUSH0 - 0.1, RUSH0 + 0.5)                                                    # lifts it out of their reach
    K.arms(S_, t, ("hold_up", 0.75 * read, 1), ("hold_up", show, 1), ("hold_high", high, 1),
           ("hand_to_mouth", 0.9 * sip, -1))
    looks = VO.listen(t, "shanta", heads, heads["padma"]) + [                  # looks, blended as angles by K.gaze()
        (waist("saroja"), on(t, LS0, LS0 + 0.75)), (waist("padma"), on(t, LS0 + 0.8, LS0 + 1.6)),   # one saree, then the other
        (K.where(PHONE) + Vector((0.0, 0.0, -0.05)), read),                                       # reads her phone
        ((heads["padma"] + heads["saroja"]) / 2, S(t, L["L14"][0] - 0.2, L["L14"][0] + 0.2) * (1 - S(t, END0, END0 + 0.4))),
        (CAM_END, S(t, END0 + 0.2, END0 + 0.75))]                                                 # and at last, at us
    shake = 0.16 * math.sin(2 * math.pi * 2.2 * t) * on(t, L["L12a"][0] + 0.35 * (L["L12a"][1] - L["L12a"][0]), L["L12a"][1] - 0.2)  # "ಫುಲ್ ಟೋಪಿ"
    yavva = on(t, L["L4a"][0] - 0.1, L["L4a"][0] + 1.0, 0.4, 0.5)
    K.gaze(S_, looks, t, nod=VO.nod(t, "shanta"), turn=shake, wide=yavva)
    K.mouth(S_, o, w); K.smile(S_, t > END0 + 0.55)
    K.idle(S_, t, amount=1 - 0.5 * sip)
    ph = K.where(PHONE)                                          # where the phone is now, for the two who grab at it

    # Padma: shows off, mocks, is shocked, asks, rushes
    Pd = P["padma"]; o, w = VO(t, "padma")
    K.arms(Pd, t, ("present", on(t, -0.5, L["L1"][1] + 0.1), 1),                    # her saree, from the first frame: "ಪ್ಯೂರ್ ಸಿಲ್ಕ್!"
           ("flap", 0.7 * on(t, L["L2"][0] + 0.3, L["L2"][1] - 0.2), 1),             # "the sarees you sell on WhatsApp!"
           ("present", on(t, L["L4"][0] - 0.1, L["L4"][1] + 0.3), 1),                # "ಆರು ಸಾವಿರ!", the hand away from
                                                                                     # Shanta (both took a picture so wide
                                                                                     # that the phone in her hand came in)
           ("flap", on(t, L["L6b"][0] + 0.1, L["L6b"][1]), -1),                     # waves Saroja away
           ("stop", on(t, L["L7"][0] - 0.1, L["L7"][0] + 1.0, 0.5), -1),            # "ತಡಿ!": wait, a hand pushed forward
           ("hands_by_face", 0.9 * shock_arms, -1),                                 # "ಅಯ್ಯಯ್ಯೋ!": a hand to her cheek, the one
                                                                                     # away from Saroja (both swept into her)
           ("explain", on(t, L["L10"][0] + 0.1, L["L10"][1]), 1),                   # "this is your WhatsApp saree?!"
           (K.reach_for(Pd, -1, ph, t), 0.85 * S(t, PW1 - 0.1, PW1 + 0.3), -1))   # grabs for the phone, once there
    K.swing_arms(Pd, feet_p, 1.0)
    looks = [heads["shanta"], (heads["saroja"], S(t, PT0 - 0.2, PT0 + 0.4)),                        # Saroja comes in
             (hem("saroja"), on(t, LOOK0, LOOK1)), (hem("padma"), on(t, LOOK1 + 0.1, LOOK2)),         # her border, then her own
             (heads["shanta"], S(t, TURN0, TURN1)), (ph, S(t, RUSH0 - 0.3, RUSH0 + 0.2))]              # Shanta; her phone
    K.gaze(Pd, looks, t, nod=VO.nod(t, "padma") + 0.25 * on(t, LOOK1 + 0.1, LOOK2), wide=max(shock, 0.6 * on(t, L["L10"][0], L["L10"][1])))
    K.mouth(Pd, o, w); K.smile(Pd, shock < 0.5 and not (L["L6b"][0] - 0.1 < t < L["L6b"][1] + 0.3) and t < TURN0)
    K.idle(Pd, t, amount=1 - run_p)

    # Saroja: waits at the back, sweeps in, boasts, is shocked, is cheated, rushes
    Sr = P["saroja"]; o, w = VO(t, "saroja")
    cheated = on(t, L["L12"][0] - 0.1, L["L12"][1] + 0.3)
    K.arms(Sr, t, ("flap", on(t, p5[0][0], p5[0][1] + 0.2), 1),                      # "ಅಷ್ಟೇನಾ?": waves the boast away
           ("present", on(t, p5[1][0], L["L6"][1] + 0.2), 1),                       # "ನಂದು ಹತ್ತು ಸಾವಿರ! ಸ್ಪೆಷಲ್ ಪೀಸ್!"
           ("explain", on(t, L["L6a"][0] + 0.1, L["L6a"][1]), 1),
           ("hands_by_face", 0.9 * shock_arms, 1),                                  # "ಅಯ್ಯಯ್ಯೋ!": a hand to her cheek, the
                                                                                     # one away from Padma
           ("shrug", 0.9 * cheated),                                                # "ಎಂಥಾ ಮೋಸ!": helpless (a hand by her
                                                                                     # face hid it for the whole line)
           (K.reach_for(Sr, -1, ph, t), 0.85 * S(t, SW1 - 0.55, SW1 + 0.1), -1))   # reaches as she arrives
    K.swing_arms(Sr, feet_s, 1.0)
    looks = [heads["padma"], (hem("padma"), on(t, LOOK0 + 0.25, LOOK2 - 0.1)),
             (heads["shanta"], S(t, TURN0, TURN1)), (ph, S(t, RUSH0 - 0.3, RUSH0 + 0.2))]
    K.gaze(Sr, looks, t, nod=VO.nod(t, "saroja"), wide=max(shock, 0.8 * cheated))
    K.mouth(Sr, o, w); K.smile(Sr, shock < 0.5 and t < L["L12"][0])
    K.idle(Sr, t, amount=1 - run_s)

    # Vimala: eats, and watches whoever is talking
    V = P["vimala"]; o, w = VO(t, "vimala")
    bite, chew = K.eating(t, 1.7 * V.get("seed", 0))
    K.arms(V, t, ("hand_to_mouth", bite, -1))
    K.gaze(V, VO.listen(t, "vimala", heads, heads["padma"]), t, wide=0.6 * on(t, p11[1][0], p11[1][1] + 0.6))
    K.mouth(V, max(o, 0.35 * chew), w); K.smile(V, True)          # cheerful, always
    K.idle(V, t)

    K.clear_all(EVERYONE)                                        # no hand, cup or phone in anybody

# ---- cameras: each returns (position, look-at point, lens); faces sit under Instagram's top bar, above the captions --
CUTS = [("padma_shows", L["L2"][0] + 1.0), ("shanta_how", L["L4"][0] - 0.15), ("padma_six", L["L4a"][0] - 0.2),
        ("shanta_yavva", B["one_better"][0]), ("saroja_in", L["L6"][0] - 0.2), ("saroja_special", LS0 - 0.15),
        ("shanta_looks", L["L6b"][0] - 0.15), ("padma_waves", L["L7"][0] + 0.85), ("borders", L["L8"][0] - 0.15),
        ("same_saree", L["L8"][1] + 0.15), ("shanta_sips", L["L9"][1] - 0.95), ("both_turn", L["L11"][0] - 0.15),
        ("shanta_900", L["L12"][0] - 0.12), ("saroja_cheated", L["L12a"][0] - 0.15), ("shanta_topi", B["new_stock"][0]),
        ("new_stock", L["L14"][1] + 0.05), ("rush", END0), ("end", 1e9)]
CUTS = [(n, ep.on_frame(c)) for n, c in CUTS]
assert all(a[1] < b[1] for a, b in zip(CUTS, CUTS[1:])), "two cuts out of order"

def shot_name(t):
    return next(n for n, c in CUTS if t < c - 1e-6)

def span(name):
    i = [n for n, _ in CUTS].index(name); return (CUTS[i - 1][1] if i else 0.0), min(CUTS[i][1], ep.seconds)

cam = K.new_camera("cam", 35); ep.sc.camera = cam
SPOT = {"padma": PA, "saroja": SA1, "vimala": VI, "shanta": SH}
def still_head(n): return Vector((SPOT[n][0], SPOT[n][1], HZ[n]))
def framed(n, turn, lens, also, rise=0.05, at=0.30, margin=0.3):
    """One person and the hands of her gesture (REACH), from `turn` as single(): just far enough to show them."""
    return K.aim_group(cam, [still_head(n)], lens, turn=turn, rise=rise, at=at, margin=margin, also=also) + (lens,)
def single(n, turn, dist, lens, rise=0.05, at=0.30):
    """One person, seen from `turn` radians round from the room's front: about 30 degrees off the way her face turns,
    so it reads three-quarter, from the front side of the line between the two who talk."""
    return K.aim_face(cam, still_head(n), dist, lens, turn, rise, at) + (lens,)
PADMA_T, SHANTA_T, SAROJA_T = -0.9, 0.9, -0.7                    # Padma faces Shanta (to her left), Shanta faces Padma,
                                                                 # Saroja faces Padma
RUSH_AT = [still_head("shanta"), Vector((PA2[0], PA2[1], HZ["padma"])), Vector((SA2[0], SA2[1], HZ["saroja"])), PHONE_AT["high"]]   # where the rush ends
def end_cam(u):                                                  # the last shot: the three and the phone, closing in as Shanta turns
    return K.aim_group(cam, RUSH_AT, 32, turn=0.0, rise=0.1, at=0.30, margin=lerp(0.55, 0.25, u))   # from the front: the two
                                                                 # face Shanta, so from her side only their backs would show
CAM_END, TGT_END = end_cam(1.0)                                  # where it ends: Shanta turns to it

def shot(name, t):
    a, b = span(name); u = (t - a) / max(b - a, 1e-6)
    if name == "padma_shows":    return framed("padma", PADMA_T, 30, REACH["padma_shows"], rise=0.2, at=0.27, margin=lerp(0.8, 0.5, u))   # Saroja
                                                                 # at the back, past her; closing in
    if name == "shanta_how":     return single("shanta", SHANTA_T, 2.0, 35)
    if name == "padma_six":      return framed("padma", PADMA_T, 35, REACH["padma_six"], rise=0.15)   # her hand too: "ಆರು ಸಾವಿರ!"
                                                                 # (from her front right she was in profile, turned to Shanta)
    if name == "shanta_yavva":   return single("shanta", SHANTA_T, 1.35 - 0.1 * u, 45, at=0.34)
    if name in ("saroja_in", "padma_waves"):                     # the two, and Saroja's hand as she shows off
        return K.aim_group(cam, [head("padma"), head("saroja")], 32, turn=0.0, rise=0.1, at=0.30, also=REACH["saroja_in"]) + (32,)
    if name == "saroja_special": return framed("saroja", SAROJA_T, 35, REACH["saroja_special"])   # her hand too
    if name == "shanta_looks":   return single("shanta", SHANTA_T, 1.9, 35)
    if name == "borders":                                         # low, both hems in one picture; Padma's eyes go from hers to her own
        w = S(t, a + 0.25, b - 0.35); at_hem = hem("saroja").lerp(hem("padma"), w)
        return K.aim_face(cam, at_hem, 1.1, 35, 0.0, 0.25, 0.35) + (35,)   # close enough that their hands are above it
    if name == "same_saree":                                      # the camera pulls back: the two, side by side, the same saree
        loc, tgt = K.aim_group(cam, [head("padma"), head("saroja")], 30, turn=0.0, rise=0.15, at=0.26, margin=0.5 + 0.3 * S(t, a, b))
        return loc, tgt, 30
    if name == "shanta_sips":    return framed("shanta", SHANTA_T, 38, REACH["shanta_sips"])   # and her tea at her mouth
    if name == "both_turn":                                       # Padma stays on the left; a little from Shanta's side, as
        return K.aim_group(cam, [head("padma"), head("saroja")], 32, turn=-0.3, rise=0.1, at=0.30) + (32,)   # both turn to her
    if name == "shanta_900":                                      # her face and the phone she shows: "ನೋಡ್ರೀ"
        return K.aim_group(cam, [still_head("shanta"), PHONE_AT["show"]], 35, turn=SHANTA_T, rise=0.05, at=0.30, margin=0.3) + (35,)
    if name == "saroja_cheated":                                  # both cheated buyers in one picture, as Saroja wails
        return K.aim_group(cam, [head("padma"), head("saroja")], 32, turn=-0.3, rise=0.1, at=0.30, also=REACH["saroja_cheated"]) + (32,)
    if name == "shanta_topi":    return single("shanta", SHANTA_T, 1.6, 40)
    if name == "new_stock":                                       # her face and the phone, read, then held up
        return K.aim_group(cam, [still_head("shanta"), PHONE_AT["read"], PHONE_AT["show"]], 35, turn=0.6, rise=0.05, at=0.30, margin=0.3) + (35,)
    if name == "rush":                                            # past Shanta's shoulder: the two burst in, side by side, for her phone
        return K.aim_group(cam, RUSH_AT, 30, turn=-0.4, rise=0.15, at=0.30, margin=0.45) + (30,)   # (from further round, her cup
                                                                 # came in front of Padma; from here Padma runs in in profile, and
                                                                 # Saroja's face shows the line the two say together)
    if name == "end":                                             # the two still grabbing as Shanta turns to us: "a hundred more"
        loc, tgt = end_cam(S(t, a, b)); return loc, tgt, 32
    raise KeyError(name)

def set_frame(f):
    t = (f - 1) / FPS
    pose(t)
    name = shot_name(t); loc, target, lens = shot(name, t)
    K.look(cam, loc, target, lens)
    return name

ep.run(set_frame, shot_name)
