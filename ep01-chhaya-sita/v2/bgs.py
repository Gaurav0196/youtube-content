# Backgrounds and props with no main characters (characters come from Flow and are layered on top).
import os, sys
import gen
gen.OUT = os.path.join(gen.HERE, "images", "bg")
E = "no people, empty scene"
gen.SHOTS = [
 ("bg_fire_dark", "a tall roaring bonfire in total darkness, embers and sparks flying upward, smoke, large empty dark space above, " + E),
 ("bg_hut_morning", "a small thatched leaf hut in a forest clearing beside a calm river, a tulsi plant on a small clay altar, a flat stone, morning sunlight, mist, wide shot, " + E),
 ("bg_forest_sunlit", "dense ancient Indian forest with tall trees, golden light rays through the canopy, a winding forest path, ferns, wide shot, " + E),
 ("deer_demon", "close-up of the face of a golden spotted deer with a large glowing eye, behind it a huge dark menacing demon shadow with horns looming among the trees, eerie, one deer"),
 ("bg_hut_afternoon", "a small thatched leaf hut at the edge of a forest clearing, late afternoon, long shadows, warm light, silent and empty, wide shot, " + E),
 ("bg_forest_path_dusk", "a forest path leading to a distant small thatched hut at dusk, orange and purple sky, long shadows, wide shot, " + E),
 ("bg_hut_dusk", "the front of a small thatched leaf hut with a plain mud wall and a doorway at dusk, a clay lamp glowing, orange red sky, " + E),
 ("bg_hut_redsky", "a small thatched hut in a forest clearing under a blood-red stormy sky, strong wind whipping leaves and dust, ominous, wide shot, " + E),
 ("bg_sky_red", "a burning red and orange sunset sky with dramatic clouds high above endless forests and hills, aerial view, " + E),
 ("prop_chariot", "an ornate golden flying palace chariot shaped like a small temple with a tiered golden roof, jewelled pillars and a silk canopy, floating, side view, isolated on a plain pure black background, no animals, no horses, no wheels, " + E),
 ("ornaments_falling", "gold necklaces, bangles and flowers falling through a sunset sky toward the forest far below, clouds, " + E),
 ("lanka_night", "night view of a golden island city with palaces and towers glowing with oil lamps, ships in the harbor, dark ocean, full moon, " + E),
 ("bg_ashoka_night", "a moonlit royal palace garden at night, a large ashoka tree with red-orange blossoms, stone path, small oil lamps, empty ground under the tree, " + E),
 ("bridge_army", "a vast army of monkey warriors crossing a long bridge of floating stones over the ocean toward a distant island city, dramatic stormy sky, sunrise, wide epic shot"),
 ("bg_battlefield", "an ancient battlefield outside a golden city at sunset, smoke, fires, broken chariots and fallen banners, dust in the air, wide shot, " + E),
 ("bg_assembly", "a wide open-air assembly ground after a war under a grey overcast sky, crowds of monkey warriors and people standing far in the background in a large circle, an empty open space in the foreground"),
 ("bg_pyre_lit", "a huge wooden funeral pyre burning with towering flames on open ground, grey sky, a silent crowd far in the distance, embers rising, " + E),
 ("bg_pyre_unlit", "a large stacked wooden pyre on open ground with the first small flames starting at its base, grey overcast sky, smoke, " + E),
 ("scroll_lamps", "a long ancient scroll unrolled on a wooden table with four small brass oil lamps along it, only the first lamp lit, dark background, " + E),
 ("sage_writing", "an old Indian sage with a long white beard writing verses on palm leaves by lamplight inside a stone hermitage, snowy Himalayan peaks in mist outside the window, one person"),
 ("bg_varanasi_dawn", "the stone steps of the ghats of Varanasi at dawn, the Ganges river, wooden boats, temples and towers in golden mist, empty steps in the foreground, " + E),
 ("bg_clearing_moon", "a moonlit forest clearing at night with a small thatched hut, a small sacred fire burning on a clay altar in the center, fireflies, silver mist, " + E),
 ("fire_small_close", "close-up of a small sacred fire in a clay altar at night, glowing embers and sparks, blurred moonlit hut behind, " + E),
 ("bg_flame_sphere", "inside a vast glowing sphere of soft golden flames, divine light, swirling fire, a calm empty space in the center, " + E),
 ("lakshmi_lotus", "the Hindu goddess Lakshmi with four arms seated on a huge pink lotus floating on still water, golden halo behind her, gold ornaments, red silk sari, divine light, temple painting style, one person"),
 ("shadow_hand_halo", "a huge dark shadowy demon hand reaching toward a glowing golden halo of divine light and recoiling as it burns, sparks, darkness versus light, " + E),
 ("temple_devotees", "devotees singing in an old Indian stone temple at night, rows of glowing oil lamps, a shrine with flowers, warm devotional light, seen from behind"),
 ("bg_mountain_dawn", "an ancient lone tree on a high mountain ledge, snow peaks, cold blue dawn light, dry leaves on the ground, empty space under the tree, " + E),
 ("yajna", "a royal Vedic fire ritual in a stone palace courtyard, priests in white pouring ghee into a huge square fire altar, flames rising high, evening"),
 ("troy_walls", "the huge stone walls of ancient Troy at dusk, hundreds of Greek warships on the beach, smoke from battle, a faint ghostly woman made of cloud and mist above the walls"),
 ("troy_battle", "ancient Greek soldiers in bronze armor and crested helmets fighting at the gates of Troy, dust and fire, dramatic sunset, wide shot"),
 ("bg_egypt_garden", "a peaceful temple garden in ancient Egypt, stone columns, palm trees, a pool with lotus flowers, the Nile and pyramids in golden distance, an empty stone bench, " + E),
 ("bg_golden_light", "soft golden divine light rays in a luminous heavenly haze, pink lotus petals floating in the air, an empty center, " + E),
 ("twin_manuscripts", "two palm-leaf manuscripts side by side on a wooden table, the left one lit warm gold by a candle, the right one lit soft blue by moonlight, dark archive, " + E),
 ("manuscript_tying", "an old palm-leaf manuscript bound with a red thread lying closed beside a flickering candle on a wooden desk, dark library, " + E),
 ("golden_line_hut", "a glowing golden line drawn on the ground in front of a small thatched hut at dusk, mysterious and ominous, empty space on the right, " + E),
 ("thumb_bg", "split background, left half a roaring orange fire, right half icy blue misty darkness with moonlight, large empty space, dramatic, " + E),
]
gen.NEG += ", horse"
if __name__ == "__main__":
    gen.main()
