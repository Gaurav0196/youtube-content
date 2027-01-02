# Ep01 v2 shot list. Times are fractions of the scene (scene lengths come from the narration).
# sprite: n=name, x/y = feet position (fraction of frame), h = height (fraction of frame height), d = depth (1 near),
#         x1/y1/h1 = end values, fi/fo = fade in/out (fraction of the shot), anim, flip, tint, glow, glowcol, rot
NIGHT, DUSK, RED, FIRE, COLD, DAY = (0.62, 0.7, 0.95), (1.0, 0.8, 0.66), (1.0, 0.66, 0.55), (1.0, 0.85, 0.7), (0.8, 0.86, 1.0), (1.0, 0.98, 0.94)
GOLD, BLUE, WHITE = (245, 210, 130), (200, 225, 250), (240, 236, 228)

def cam(z0=1.0, z1=1.08, x0=0, x1=0, y0=0, y1=0, par=1.0): return dict(z0=z0, z1=z1, x0=x0, x1=x1, y0=y0, y1=y1, par=par)
def S(n, x, y, h, **k): return dict(n=n, x=x, y=y, h=h, **k)
def T(s, t, x=0.5, y=0.13, size=58, col=GOLD, **k): return dict(s=s, t=t, x=x, y=y, size=size, col=col, **k)
def stamp(s, t, x=0.77, y=0.12, size=40): return dict(s=s, t=t, x=x, y=y, size=size, col=GOLD, font="sans", box=(200, 150, 70))
def fire_glow(x, y, r=0.3, amt=0.3): return ("glow", dict(x=x, y=y, r=r, amt=amt, col=(1.0, 0.5, 0.15), flick=0.3))
def embers(x, y, w=0.2, n=60, **k): return ("embers", dict(x=x, y=y, w=w, n=n, **k))
def ten_heads(x, y, h, t, a=0.5):  # Ravana's ten-headed shadow: one silhouette fanned out
    return [S("pose_ravana_reaching", x, y, h, rot=r, dark=(0.04, 0.01, 0.02), a=a * (1 if r == 0 else 0.55), fi=t, shadow=False, anim="none", d=0.5)
            for r in (-15, 15, -8, 8, 0)]

SCENES = {
 "cold_open": {"shots": [
    dict(span=(0, 0.63), bg="bg_forest_night", cam=cam(1.0, 1.14, 0, 0, 20, -10),
         sprites=[S("prop_deer_standing", 0.52, 0.8, 0.3, x1=0.56, d=0.55, fi=(0.15, 0.45), glow=0.6, glowcol=(1, 0.8, 0.35), anim="breathe", shadow=False)],
         fx=[("fireflies", dict(n=40)), ("fog", dict(amt=0.3, top=0.5, col=(0.55, 0.62, 0.78)))]),
    dict(span=(0.63, 1), bg="deer_demon_closeup", cam=cam(1.02, 1.16, 30, -20),
         fx=[("fireflies", dict(n=18, y0=0.1)), ("fog", dict(amt=0.25, top=0.3, col=(0.3, 0.4, 0.45)))]),
 ]},
 "title": {"shots": [
    dict(span=(0, 1), bg="bg_pyre", grade=(0.42, 0.34, 0.32), cam=cam(1.1, 1.0),
         sprites=[S("char_sita_B", 0.42, 0.98, 0.62, tint=FIRE, d=0.9), S("char_shadow_sita_B", 0.58, 0.98, 0.62, flip=True, a=0.8, glow=0.5, glowcol=(0.5, 0.7, 1), anim="float", d=0.9)],
         fx_back=[fire_glow(0.5, 0.72, 0.45, 0.35)], fx=[embers(0.5, 0.9, 0.3, 80)]),
 ], "texts": [T("THE INKED ARCHIVE  ·  FILE 02", (0.05, 0.93), y=0.08, size=30, font="en"),
              T("असली सीता", (0.1, 0.93), y=0.2, size=104), T("या छाया सीता?", (0.25, 0.93), y=0.34, size=84, col=BLUE)]},
 "archive": {"shots": [
    dict(span=(0, 0.42), bg="bg_library", cam=cam(1.0, 1.12, 0, 0, 10, -10), fx=[("motes", dict(n=60)), fire_glow(0.29, 0.66, 0.2, 0.25)]),
    dict(span=(0.42, 1), bg="bg_two_manuscripts", cam=cam(1.0, 1.1, -40, 40),
         fx=[fire_glow(0.36, 0.62, 0.26, 0.2), ("glow", dict(x=0.6, y=0.6, r=0.3, amt=0.18, col=(0.4, 0.6, 1.0), t=(0.65, 1), flick=0.05)), ("motes", dict(n=40))]),
 ], "texts": [T("THE INKED ARCHIVE", (0.03, 0.38), y=0.14, size=78, font="en"), T("मूल ग्रंथ क्या कहता है", (0.08, 0.38), y=0.26, size=46, col=WHITE),
              T("महर्षि वाल्मीकि · रामायण", (0.44, 0.68), x=0.33, y=0.16, size=52), T("गोस्वामी तुलसीदास · रामचरितमानस (1574 ई.)", (0.66, 0.97), x=0.6, y=0.16, size=48, col=BLUE)]},
 "panchavati": {"shots": [
    dict(span=(0, 0.42), bg="bg_river_dawn", cam=cam(1.0, 1.1, -30, 30), fx=[("motes", dict(n=25, col=(1, 0.95, 0.7)))]),
    dict(span=(0.42, 1), bg="bg_hut_day", cam=cam(1.04, 1.1, 20, -20),
         sprites=[S("pose_lakshman_guard", 0.13, 0.95, 0.56, tint=DAY), S("char_ram_B", 0.28, 0.96, 0.58, tint=DAY), S("char_sita_B", 0.4, 0.95, 0.53, tint=DAY)],
         fx=[("motes", dict(n=25, col=(1, 0.95, 0.7)))]),
 ], "texts": [stamp("वाल्मीकि रामायण · अरण्य कांड", (0.06, 0.4)), T("पंचवटी · गोदावरी तट", (0.5, 0.95), y=0.1, size=46, col=WHITE)]},
 "golden_deer": {"shots": [
    dict(span=(0, 0.5), bg="bg_hut_day", cam=cam(1.0, 1.1, -30, -50),
         sprites=[S("prop_deer_standing", 0.2, 0.78, 0.24, x1=0.24, d=0.6, fi=(0.0, 0.2), glow=0.7, glowcol=(1, 0.8, 0.3), shadow=False),
                  S("pose_sita_pointing", 0.62, 0.96, 0.56, tint=DAY, fi=(0.15, 0.35))],
         fx=[("motes", dict(n=30, col=(1, 0.85, 0.4)))]),
    dict(span=(0.5, 1), bg="deer_demon_closeup", grade=(0.85, 0.8, 0.8), cam=cam(1.0, 1.14, -20, 10), fx=[("fog", dict(amt=0.25, top=0.4, col=(0.2, 0.25, 0.3)))]),
 ], "texts": [T("मारीच", (0.7, 0.97), x=0.24, y=0.18, size=80, col=(235, 90, 70))]},
 "chase": {"shots": [
    dict(span=(0, 0.48), bg="bg_forest_sunlit", cam=cam(1.02, 1.1, -50, 50),
         sprites=[S("prop_deer_leaping", 0.55, 0.78, 0.3, x1=1.2, d=0.65, glow=0.5, glowcol=(1, 0.8, 0.3), anim="run", ease=False, shadow=False),
                  S("pose_ram_running", -0.1, 0.97, 0.6, x1=0.62, anim="run", tint=DAY, ease=False)],
         fx=[("motes", dict(n=30, col=(1, 0.95, 0.7)))]),
    dict(span=(0.48, 1), bg="bg_forest_sunlit", cam=cam(1.1, 1.16, 40, 20),
         sprites=[S("pose_ram_drawing_bow", 0.3, 0.97, 0.64, tint=DAY),
                  S("prop_deer_leaping", 0.86, 0.76, 0.24, d=0.6, rot=0, rot1=-70, y1=0.82, fo=(0.35, 0.55), glow=0.4, shadow=False)],
         fx=[("arrow", dict(at=(0.08, 0.2), p=(0.42, 0.55, 0.86, 0.68))), ("flash", dict(at=0.2, amt=0.35, decay=8))]),
 ], "texts": [T("हा सीते!  हा लक्ष्मण!", (0.76, 0.99), y=0.18, size=86, col=(240, 120, 90))]},
 "lakshman_leaves": {"shots": [
    dict(span=(0, 0.3), bg="bg_hut_afternoon", cam=cam(1.02, 1.1, 0, 30),
         sprites=[S("pose_sita_pleading", 0.3, 0.96, 0.56, tint=DUSK), S("pose_lakshman_guard", 0.56, 0.96, 0.6, tint=DUSK)]),
    dict(span=(0.3, 0.77), bg="bg_hut_afternoon", cam=cam(1.06, 1.12, 40, 60),
         sprites=[S("pose_sita_head_bowed", 0.26, 0.95, 0.54, tint=DUSK), S("pose_lakshman_walking_away", 0.5, 0.97, 0.6, x1=1.1, anim="walk", tint=DUSK, ease=False)]),
    dict(span=(0.77, 1), bg="bg_hut_afternoon", cam=cam(1.0, 1.08, -20, -30),
         sprites=[S("char_sita_B", 0.5, 0.86, 0.36, tint=DUSK, d=0.65)], fx=[("fog", dict(amt=0.15, top=0.55, col=(0.9, 0.75, 0.6)))]),
 ], "texts": [stamp("वाल्मीकि रामायण में कोई\nलक्ष्मण रेखा नहीं खींची जाती", (0.6, 0.98), x=0.74, y=0.16, size=42)]},
 "sadhu": {"shots": [
    dict(span=(0, 0.49), bg="bg_forest_path_dusk", cam=cam(1.0, 1.1, -30, 10),
         sprites=[S("pose_sadhu_walking", 0.22, 0.98, 0.56, x1=0.48, h1=0.46, y1=0.92, flip=True, anim="walk", tint=DUSK, ease=False)]),
    dict(span=(0.49, 1), bg="bg_hut_dusk", cam=cam(1.02, 1.12, 20, 0),
         sprites=ten_heads(0.7, 0.9, 0.95, (0.75, 0.95)) + [S("pose_sita_offering", 0.32, 0.96, 0.46, tint=DUSK), S("pose_sadhu_standing", 0.64, 0.97, 0.6, tint=DUSK)],
         fx=[fire_glow(0.53, 0.62, 0.12, 0.2)]),
 ], "texts": [T("संन्यासी के वेश में रावण", (0.82, 0.99), y=0.12, size=56, col=(240, 140, 100))]},
 "abduction": {"shots": [
    dict(span=(0, 0.46), bg="bg_hut_redsky", cam=cam(1.0, 1.1), shake=5,
         sprites=[S("pose_sita_fear", 0.3, 0.96, 0.56, tint=RED), S("pose_ravana_reaching", 0.66, 0.99, 0.82, fi=(0, 0.12), tint=RED, glow=0.15, glowcol=(1, 0.3, 0.1))],
         fx=[("flash", dict(at=0.02, amt=0.5, col=(1, 0.6, 0.4)))]),
    dict(span=(0.46, 1), bg="bg_sky_red", cam=cam(1.0, 1.06, 0, 0),
         sprites=[S("pose_ravana_reaching", -0.18, 0.5, 0.3, x1=0.9, d=0.7, tint=RED, shadow=False, anim="float", ease=False),
                  S("pose_sita_fear", -0.1, 0.52, 0.24, x1=0.98, d=0.7, tint=RED, shadow=False, anim="float", ease=False),
                  S("prop_vimana", -0.15, 0.66, 0.36, x1=0.93, d=0.7, shadow=False, anim="float", ease=False, glow=0.3, glowcol=(1, 0.7, 0.3))],
         fx=[("motes", dict(n=40, col=(1, 0.5, 0.3)))]),
 ], "texts": [stamp("वाल्मीकि: रावण स्वयं सीता को उठा ले जाता है", (0.6, 0.98), x=0.5, y=0.1, size=42)]},
 "ashoka": {"shots": [
    dict(span=(0, 0.36), bg="bg_lanka_night", cam=cam(1.0, 1.12, -20, 20), fx=[("motes", dict(n=30, col=(1, 0.85, 0.5)))]),
    dict(span=(0.36, 1), bg="bg_ashoka_night", cam=cam(1.02, 1.1, -20, 0),
         sprites=[S("pose_sita_sitting_sad", 0.3, 0.93, 0.36, tint=NIGHT), S("pose_ravana_reaching", 0.82, 0.98, 0.72, fi=(0.15, 0.35), tint=NIGHT)],
         fx=[("line", dict(pts=[(0.47, 0.9), (0.5, 0.88), (0.53, 0.86)], at=(0.5, 0.62), w=3, col=(0.7, 1.0, 0.5))), ("fireflies", dict(n=15))]),
 ], "texts": [T("लंका", (0.05, 0.33), y=0.12, size=72), T("तृणमन्तरतः कृत्वा", (0.6, 0.98), y=0.1, size=54, col=(190, 240, 160)),
              T("सुन्दर कांड · सर्ग 21", (0.62, 0.98), y=0.19, size=34, col=WHITE, font="sans")]},
 "war": {"shots": [
    dict(span=(0, 0.48), bg="bg_bridge_army", cam=cam(1.0, 1.1, -50, 40)),
    dict(span=(0.48, 1), bg="bg_battlefield", cam=cam(1.04, 1.1), shake=6, shake_at=(0.45, 0.7),
         sprites=[S("pose_ram_drawing_bow", 0.24, 0.97, 0.62, tint=FIRE),
                  S("pose_ravana_reaching", 0.8, 0.99, 0.78, rot=0, rot1=-80, x1=0.9, y1=1.02, fo=(0.75, 0.95), tint=FIRE)],
         fx=[("arrow", dict(at=(0.15, 0.32), p=(0.36, 0.55, 0.78, 0.45), col=(1, 0.7, 0.3))), ("flash", dict(at=0.33, amt=0.6)), embers(0.75, 1.0, 0.3, 50)]),
 ]},
 "harsh_words": {"shots": [
    dict(span=(0, 0.55), bg="bg_assembly", grade=(0.82, 0.87, 0.98), cam=cam(1.0, 1.06, 0, 0),
         sprites=[S("char_ram_B", 0.3, 0.97, 0.6, tint=COLD), S("pose_sita_head_bowed", 0.72, 0.96, 0.54, tint=COLD)],
         fx=[("fog", dict(amt=0.2, top=0.4, col=(0.7, 0.75, 0.82)))]),
    dict(span=(0.55, 1), bg="bg_assembly", grade=(0.75, 0.8, 0.92), cam=cam(1.12, 1.2, -60, -60, -40, -40),
         sprites=[S("pose_sita_head_bowed", 0.62, 1.32, 1.05, tint=COLD)], fx=[("fog", dict(amt=0.2, top=0.3, col=(0.7, 0.75, 0.82)))]),
 ], "texts": [stamp("वाल्मीकि रामायण · युद्ध कांड", (0.05, 0.45))]},
 "pyre": {"shots": [
    dict(span=(0, 0.36), bg="bg_pyre", cam=cam(1.0, 1.08),
         sprites=[S("pose_lakshman_guard", 0.24, 0.97, 0.58, tint=FIRE), S("pose_sita_head_bowed", 0.78, 0.96, 0.54, tint=FIRE)],
         fx_back=[fire_glow(0.5, 0.7, 0.35, 0.3)], fx=[embers(0.5, 0.82, 0.18, 60)]),
    dict(span=(0.36, 0.77), bg="bg_pyre", cam=cam(1.08, 1.14, 60, 60),
         sprites=[S("pose_sita_praying", 0.76, 1.0, 0.7, tint=FIRE, glow=0.12, glowcol=(1, 0.6, 0.3))],
         fx_back=[fire_glow(0.5, 0.7, 0.35, 0.35)], fx=[embers(0.5, 0.82, 0.18, 60)]),
    dict(span=(0.77, 1), bg="bg_pyre", cam=cam(1.0, 1.1),
         sprites=[S("pose_sita_walking_away", 0.5, 1.02, 0.62, y1=0.86, h1=0.34, fo=(0.6, 0.85), anim="walk", tint=FIRE)],
         fx_back=[fire_glow(0.5, 0.7, 0.35, 0.35)], fx=[embers(0.5, 0.82, 0.2, 90), ("flash", dict(at=0.82, amt=0.5, col=(1, 0.6, 0.3), decay=5))]),
 ]},
 "agni": {"shots": [
    dict(span=(0, 0.52), bg="bg_pyre", cam=cam(1.0, 1.1, 0, 0, 0, -20),
         sprites=[S("char_ram_B", 0.15, 0.98, 0.6, tint=FIRE),
                  S("pose_agni_rising", 0.5, 0.88, 0.5, y1=0.78, fi=(0.0, 0.2), glow=0.6, glowcol=(1, 0.6, 0.2), shadow=False, anim="float"),
                  S("char_sita_B", 0.64, 0.96, 0.52, fi=(0.3, 0.5), tint=FIRE, glow=0.25, glowcol=(1, 0.8, 0.4))],
         fx_back=[fire_glow(0.5, 0.7, 0.4, 0.4)], fx=[embers(0.5, 0.85, 0.22, 90)]),
    dict(span=(0.52, 1), bg="bg_pyre", grade=(1.0, 0.92, 0.82), cam=cam(1.06, 1.14),
         sprites=[S("char_ram_B", 0.4, 0.99, 0.66, tint=FIRE), S("char_sita_B", 0.56, 0.98, 0.6, tint=FIRE, glow=0.15, glowcol=(1, 0.8, 0.4))],
         fx_back=[fire_glow(0.5, 0.65, 0.35, 0.2)], fx=[embers(0.5, 0.85, 0.22, 40)]),
 ], "texts": [T("“वाल्मीकि में सीता एक ही हैं”", (0.74, 0.98), y=0.14, size=62)]},
 "timeline": {"shots": [
    dict(span=(0, 0.34), bg="bg_scroll_lamps", cam=cam(1.0, 1.08, -40, 40),
         fx=[("glow", dict(x=0.115, y=0.78, r=0.12, amt=0.5, col=(1, 0.75, 0.35), d=0.8))]),
    dict(span=(0.34, 0.74), bg="bg_hermitage_sage", cam=cam(1.0, 1.1, 30, -20), fx=[fire_glow(0.66, 0.72, 0.15, 0.25), ("motes", dict(n=30))]),
    dict(span=(0.74, 1), bg="bg_varanasi_dawn", cam=cam(1.02, 1.1, -20, 20),
         sprites=[S("pose_tulsidas_writing", 0.3, 0.97, 0.42, tint=DAY)], fx=[("fog", dict(amt=0.18, top=0.45, col=(1, 0.92, 0.8)))]),
 ], "texts": [T("वाल्मीकि रामायण", (0.05, 0.33), y=0.14, size=56), T("कूर्म पुराण: अग्नि देव असली सीता को छिपा लेते हैं", (0.36, 0.56), y=0.12, size=48),
              T("अध्यात्म रामायण: योजना स्वयं श्री राम की", (0.57, 0.73), y=0.12, size=48), T("तुलसीदास · रामचरितमानस", (0.77, 0.99), y=0.12, size=56, col=BLUE)]},
 "manas_instruction": {"shots": [
    dict(span=(0, 1), bg="bg_hut_moonlit", cam=cam(1.0, 1.12, 0, -20, 0, 20),
         sprites=[S("char_ram_B", 0.3, 0.98, 0.6, tint=NIGHT), S("char_sita_B", 0.74, 0.98, 0.56, tint=NIGHT)],
         fx_back=[fire_glow(0.53, 0.63, 0.14, 0.35)], fx=[embers(0.53, 0.66, 0.04, 25, hgt=0.4), ("fireflies", dict(n=25))]),
 ], "texts": [stamp("रामचरितमानस · अरण्य कांड", (0.04, 0.38), x=0.5, y=0.1),
              T("तुम्ह पावक महुँ करहु निवासा।\nजौ लगि करौं निसाचर नासा॥", (0.4, 0.99), y=0.16, size=60),
              T("जब तक मैं राक्षसों का नाश करूँ, तब तक तुम अग्नि में निवास करो", (0.62, 0.99), y=0.34, size=34, col=WHITE, font="sans")]},
 "into_fire": {"shots": [
    dict(span=(0, 0.5), bg="bg_hut_moonlit", cam=cam(1.04, 1.12),
         sprites=[S("char_shadow_sita_B", 0.72, 0.97, 0.52, fi=(0.45, 0.85), a=0.8, glow=0.5, glowcol=(0.5, 0.7, 1), anim="float"),
                  S("pose_sita_golden_radiant", 0.72, 0.97, 0.52, x1=0.55, y1=0.7, h1=0.26, fo=(0.55, 0.9), glow=0.6, glowcol=(1, 0.75, 0.3), shadow=False)],
         fx_back=[fire_glow(0.53, 0.63, 0.14, 0.35)], fx=[embers(0.53, 0.66, 0.05, 30, hgt=0.4), ("flash", dict(at=0.75, amt=0.35, col=(1, 0.7, 0.3), decay=6))]),
    dict(span=(0.5, 1), bg="bg_hut_moonlit", cam=cam(1.08, 1.12, 40, 40),
         sprites=[S("pose_lakshman_walking_away", -0.05, 0.86, 0.36, x1=0.36, d=0.6, anim="walk", tint=NIGHT, ease=False),
                  S("char_shadow_sita_B", 0.7, 0.98, 0.56, a=0.8, glow=0.5, glowcol=(0.5, 0.7, 1), anim="float")],
         fx_back=[fire_glow(0.53, 0.63, 0.12, 0.25)], fx=[("fireflies", dict(n=20))]),
 ], "texts": [T("प्रतिबिंब", (0.52, 0.74), x=0.72, y=0.18, size=72, col=BLUE), T("“लछिमनहूँ यह मरमु न जाना”", (0.64, 0.98), y=0.12, size=56)]},
 "shadow_taken": {"shots": [
    dict(span=(0, 0.56), bg="bg_sky_red", cam=cam(1.0, 1.06),
         sprites=[S("pose_ravana_reaching", -0.18, 0.5, 0.3, x1=0.88, d=0.7, tint=RED, shadow=False, anim="float", ease=False),
                  S("char_shadow_sita_B", -0.08, 0.53, 0.25, x1=0.98, d=0.7, a=0.85, glow=0.5, glowcol=(0.5, 0.7, 1), shadow=False, anim="float", ease=False),
                  S("prop_vimana", -0.15, 0.66, 0.36, x1=0.91, d=0.7, shadow=False, anim="float", ease=False, glow=0.3, glowcol=(1, 0.7, 0.3))]),
    dict(span=(0.56, 1), bg="bg_flame_sphere", cam=cam(1.0, 1.08),
         sprites=[S("pose_sita_golden_meditating", 0.5, 0.86, 0.5, glow=0.5, glowcol=(1, 0.8, 0.4), shadow=False, anim="float")],
         fx=[embers(0.5, 1.0, 0.45, 50, col=(1, 0.8, 0.4))]),
 ], "texts": [T("रावण ले गया: प्रतिबिंब", (0.1, 0.5), y=0.12, size=56, col=BLUE), T("असली सीता: अग्नि में सुरक्षित", (0.62, 0.98), y=0.12, size=60)]},
 "manas_return": {"shots": [
    dict(span=(0, 0.45), bg="bg_pyre", cam=cam(1.0, 1.08),
         sprites=[S("pose_shadow_dissolving", 0.82, 0.97, 0.56, x1=0.58, h1=0.42, y1=0.88, fo=(0.5, 0.95), a=0.85, glow=0.4, glowcol=(0.5, 0.7, 1), anim="walk")],
         fx_back=[fire_glow(0.5, 0.7, 0.38, 0.35)], fx=[embers(0.5, 0.82, 0.2, 70), ("ash", dict(x=0.8, x1=0.58, y=0.7, t=(0.4, 1), ramp=0.1))]),
    dict(span=(0.45, 1), bg="bg_pyre", cam=cam(1.04, 1.12),
         sprites=[S("char_ram_B", 0.15, 0.98, 0.6, tint=FIRE),
                  S("char_sita_B", 0.5, 0.9, 0.36, y1=0.98, h1=0.6, fi=(0.0, 0.3), glow=0.9, glowcol=(1, 0.8, 0.35))],
         fx_back=[fire_glow(0.5, 0.7, 0.4, 0.4)], fx=[embers(0.5, 0.85, 0.25, 90, col=(1, 0.8, 0.4)), ("flash", dict(at=0.02, amt=0.6, col=(1, 0.8, 0.4), decay=5))]),
 ], "texts": [stamp("रामचरितमानस · लंका कांड", (0.04, 0.4)), T("परीक्षा नहीं, अदला-बदली", (0.69, 0.98), y=0.14, size=72)]},
 "why": {"shots": [
    dict(span=(0, 0.4), bg="bg_lakshmi_lotus", cam=cam(1.0, 1.1, 0, 0, 20, 0), fx=[("rays", dict(x=0.5, y=0.2, amt=0.12)), ("petals", dict(n=20))]),
    dict(span=(0.4, 0.7), bg="bg_dark_halo", cam=cam(1.0, 1.1), shake=3, shake_at=(0.3, 0.6), fx=[("glow", dict(x=0.47, y=0.45, r=0.3, amt=0.2, col=(1, 0.8, 0.4), flick=0.15))]),
    dict(span=(0.7, 1), bg="bg_temple_devotees", cam=cam(1.0, 1.1, 0, 0, 20, -20), fx=[("motes", dict(n=40))]),
 ], "texts": [T("भक्ति परंपरा: सीता = लक्ष्मी, जगन्माता", (0.06, 0.38), y=0.1, size=54),
              T("क्या कोई राक्षस जगन्माता को छू सकता है?", (0.42, 0.56), y=0.12, size=52, col=WHITE),
              T("क्या राम सचमुच संदेह कर सकते हैं?", (0.56, 0.69), y=0.12, size=52, col=WHITE),
              T("देवी कभी रावण के हाथ नहीं आईं", (0.74, 0.98), y=0.12, size=60)]},
 "draupadi": {"shots": [
    dict(span=(0, 0.5), bg="bg_mountain_dawn", cam=cam(1.0, 1.1, 0, 30),
         sprites=[S("pose_shadow_meditating", 0.4, 0.7, 0.26, d=0.6, a=0.85, glow=0.5, glowcol=(0.5, 0.7, 1), shadow=False, anim="float")],
         fx=[("fog", dict(amt=0.25, top=0.5, col=(0.7, 0.78, 0.9)))]),
    dict(span=(0.5, 1), bg="bg_yajna", cam=cam(1.0, 1.1, 0, 0, 0, -20),
         sprites=[S("pose_draupadi_rising", 0.5, 0.66, 0.34, y1=0.56, h1=0.44, fi=(0.1, 0.4), glow=0.5, glowcol=(1, 0.5, 0.2), shadow=False, anim="float")],
         fx_back=[fire_glow(0.49, 0.5, 0.3, 0.3)], fx=[embers(0.49, 0.6, 0.12, 70)]),
 ], "texts": [stamp("ब्रह्मवैवर्त पुराण", (0.05, 0.45)), T("छाया सीता की तपस्या", (0.15, 0.45), y=0.24, size=48, col=BLUE),
              T("द्रौपदी", (0.68, 0.98), y=0.14, size=90, col=(240, 140, 90))]},
 "helen": {"shots": [
    dict(span=(0, 0.36), bg="bg_troy_walls", cam=cam(1.0, 1.1, -30, 30),
         sprites=[S("pose_helen_seated", 0.55, 0.42, 0.3, d=0.4, a=0.5, tint=(0.6, 0.75, 1.0), glow=0.5, glowcol=(0.6, 0.75, 1), shadow=False, anim="float", fi=(0.2, 0.5))],
         fx=[("fog", dict(amt=0.2, top=0.2, col=(0.6, 0.6, 0.7)))]),
    dict(span=(0.36, 0.66), bg="bg_troy_battle", cam=cam(1.0, 1.1, 30, -30), shake=3, fx=[embers(0.5, 1.0, 0.5, 60)]),
    dict(span=(0.66, 1), bg="bg_egypt_garden", cam=cam(1.02, 1.1, -30, 0),
         sprites=[S("pose_helen_seated", 0.62, 0.97, 0.5, tint=DAY)], fx=[("motes", dict(n=30, col=(1, 0.95, 0.75)))]),
 ], "texts": [T("प्राचीन यूनान · ट्रॉय की हेलेन", (0.05, 0.34), y=0.12, size=56, col=WHITE),
              T("स्टेसिकोरस · यूरिपिडीज़ (412 ई.पू.)", (0.2, 0.36), y=0.22, size=40, col=GOLD, font="sans"),
              T("दस वर्ष का युद्ध, एक छाया के लिए", (0.4, 0.65), y=0.12, size=58), T("असली हेलेन: मिस्र में सुरक्षित", (0.7, 0.98), y=0.12, size=58)]},
 "two_sitas": {"shots": [
    dict(span=(0, 0.5), bg="bg_pyre", cam=cam(1.0, 1.08, 30, 0),
         sprites=[S("char_sita_B", 0.3, 0.99, 0.66, tint=FIRE, glow=0.1, glowcol=(1, 0.6, 0.3))],
         fx_back=[fire_glow(0.5, 0.7, 0.38, 0.35)], fx=[embers(0.5, 0.85, 0.2, 60)]),
    dict(span=(0.5, 1), bg="bg_golden_light", cam=cam(1.0, 1.08),
         sprites=[S("char_sita_B", 0.5, 0.98, 0.7, tint=(1.08, 1.0, 0.86), glow=0.45, glowcol=(1, 0.85, 0.5), shadow=False)],
         fx=[("petals", dict(n=30)), ("rays", dict(x=0.5, y=-0.1, amt=0.1))]),
 ], "texts": [T("वाल्मीकि की सीता", (0.12, 0.46), x=0.68, y=0.16, size=64), T("अपना दुख स्वयं सहती हैं", (0.2, 0.46), x=0.68, y=0.27, size=40, col=WHITE, font="sans"),
              T("तुलसीदास की सीता", (0.54, 0.78), y=0.12, size=64, col=GOLD),
              T("दोनों अपनी जगह सच्ची हैं", (0.8, 0.98), y=0.12, size=64, col=GOLD)]},
 "outro": {"shots": [
    dict(span=(0, 0.48), bg="bg_library", cam=cam(1.05, 1.0, 0, 0), fx=[("motes", dict(n=50)), fire_glow(0.29, 0.66, 0.2, 0.25)]),
    dict(span=(0.48, 1), bg="bg_hut_dusk", cam=cam(1.0, 1.1, 0, 0, 0, 30),
         fx=[("line", dict(pts=[(0.18 + 0.032 * k, 0.86 - 0.004 * (k % 3)) for k in range(18)], at=(0.05, 0.35), w=5)), fire_glow(0.53, 0.62, 0.1, 0.15)]),
 ], "texts": [T("आपको किस सीता की कथा अधिक गहरी लगती है?\nवाल्मीकि की या तुलसीदास की?", (0.04, 0.46), y=0.2, size=52, col=WHITE),
              stamp("अगला अध्याय: लक्ष्मण रेखा का रहस्य", (0.52, 0.8), x=0.5, y=0.14, size=48),
              T("सब्सक्राइब करें", (0.8, 0.99), y=0.12, size=60), T("THE INKED ARCHIVE", (0.82, 0.99), y=0.22, size=48, font="en")]},
}

# Veo clips: scene -> [(clip, start, end, clip_in, speed)] in scene seconds (voice_el timing)
CLIPS = {
 "cold_open": [("clip01_deer_forest", 0.0, 9.6, 0.0, 1.0)],
 "golden_deer": [("clip02_sita_points_deer", 0.0, 9.3, 0.0, 1.0)],
 "chase": [("clip03_ram_runs", 0.0, 5.0, 0.0, 1.0), ("clip04_ram_shoots", 5.0, 15.5, 2.0, 0.76)],
 "lakshman_leaves": [("clip05_lakshman_leaves", 6.5, 16.5, 0.0, 1.0)],
 "sadhu": [("clip06_sadhu_walks", 0.0, 7.9, 0.0, 1.0)],
 "abduction": [("clip07_ravana_seizes", 0.0, 7.9, 0.0, 1.0), ("clip08_chariot_flies", 8.4, 16.4, 0.0, 1.0)],
 "pyre": [("clip10_sita_enters_fire", 14.4, 18.4, 0.0, 1.0)],
 "agni": [("clip11_agni_rises", 0.0, 7.4, 0.0, 0.8)],
 "into_fire": [("clip12_golden_sita_into_fire", 0.0, 9.9, 0.0, 1.0)],
 "manas_return": [("clip13_shadow_to_ash", 0.0, 10.6, 0.0, 0.93), ("clip14_golden_sita_emerges", 11.2, 21.2, 0.0, 1.0)],
 "draupadi": [("clip15_draupadi_rises", 11.9, 23.3, 0.0, 0.88)],
}
