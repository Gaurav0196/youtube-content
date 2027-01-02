# Generates the painted 2.5D scene images locally with DreamShaper XL Lightning (openrail++).
# Resumable: skips images that already exist. Usage: python gen.py [max_minutes] [only_code ...]
import os, sys, time, torch
from diffusers import StableDiffusionXLPipeline, DPMSolverSDEScheduler
from compel import CompelForSDXL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "images")
STYLE = ("2.5D painted animated film still, hand-painted digital illustration, Indian miniature painting colors, "
         "painterly textures, cinematic lighting, glowing rim light, atmospheric depth, masterpiece")
NEG = ("text, letters, watermark, signature, logo, photo, photorealistic, 3d render, duplicate, twins, clone, "
       "two heads, extra head, extra body, extra limbs, extra legs, extra arms, deformed, disfigured, bad anatomy, "
       "bad hands, blurry, lowres, jpeg artifacts, modern clothes")

SITA = "Sita, a young Indian woman with a long black braid, small red bindi, saffron-yellow cotton sari with a thin red border"
SHADOW = "a (translucent glowing pale-blue ghostly)1.3 young Indian woman in a sari with a long braid, her body made of blue mist and moonlight"
RAM = "Rama, a (blue-skinned)1.5 young Indian prince with (light blue skin)1.4 with black hair in a topknot, ochre hermit robes, holding a wooden longbow"
LAK = "Lakshmana, a fair-skinned young Indian warrior with a topknot, ochre hermit robes, a bow on his back"
SADHU = "an old ascetic with a long grey beard in a saffron hooded robe holding a wooden staff and a brass water pot"
RAVANA = "Ravana, a giant demon king with dark skin, a thick black beard, a tall gold crown and gold armor"
AGNI = "Agni the fire god, his body glowing like molten gold, hair and beard made of flames"
DEER = "a magical golden deer with jewel-like silver spots"
HUT = "a small thatched leaf hut"

SHOTS = [
 ("01a_cold_open", "wide shot of a dense ancient Indian forest at night, giant banyan trees with hanging roots, full moon behind clouds, fireflies, silver mist, a narrow path into darkness, no people"),
 ("01b_cold_open", f"solo, {DEER} glowing softly in a misty moonlit forest clearing, fireflies, dark trees framing it, one deer"),
 ("02a_title", f"two women standing back to back before a tall roaring fire in darkness, one is {SITA} lit warm orange, the other is {SHADOW}, embers flying, large empty dark sky above"),
 ("03a_archive", "interior of an ancient candlelit library, tall wooden shelves full of rolled palm-leaf manuscripts, dust floating in warm candlelight beams, deep shadows, no people"),
 ("03b_archive", "close-up of an old palm-leaf manuscript open on a wooden desk, faded Sanskrit script lines, a burning brass oil lamp beside it, warm golden light"),
 ("03c_archive", "close-up of an old handwritten manuscript bound in red cloth on a wooden book stand, a quill and ink pot, candlelight mixed with blue moonlight from a window"),
 ("04a_panchavati", f"wide landscape of the Godavari river at sunrise, calm water, green forested hills, {HUT} on the riverbank, deer grazing, birds flying, golden morning light"),
 ("04b_panchavati", f"{HUT} in a forest clearing by a river, in front of it {RAM} sitting on a stone, {SITA} watering a tulsi plant, {LAK} standing guard, peaceful morning light"),
 ("05a_golden_deer", f"solo, {DEER} stepping out of the forest edge beside {HUT}, sunlight catching its shining golden fur, flowers and tall grass, one deer"),
 ("05b_golden_deer", f"{SITA} standing at the doorway of {HUT}, pointing with wonder toward a glowing golden deer at the forest edge, afternoon light"),
 ("05c_golden_deer", "close-up of a golden deer's face and large eye, behind it a huge dark menacing demon shadow looming in the forest, eerie contrast of beauty and evil"),
 ("06a_chase", f"{RAM} running fast through a dense sunlit forest holding his bow, dust and motion, light rays through the trees, a golden deer leaping far ahead"),
 ("06b_chase", f"solo, {RAM} drawing his longbow at full stretch and aiming an arrow, intense focus, blurred forest behind, shaft of sunlight on his face"),
 ("06c_chase", "a golden deer falling in the forest undergrowth, its body dissolving into a dark demon shape and golden mist, twilight"),
 ("07a_lakshman", f"{SITA} pleading urgently with {LAK} outside {HUT}, her hand raised, fear on her face, he looks conflicted, late afternoon light"),
 ("07b_lakshman", f"{LAK} walking away into the forest, looking back over his shoulder with pain, a woman standing small and alone by a hut in the distance"),
 ("07c_lakshman", f"solo, {SITA} alone at the doorway of {HUT}, anxious, looking toward the forest, long shadows, empty silent clearing"),
 ("08a_sadhu", f"solo, {SADHU} walking slowly along a forest path toward {HUT} at dusk, orange and purple sky, long shadow stretching ahead"),
 ("08b_sadhu", f"{SITA} respectfully offering food on a leaf plate to {SADHU} outside {HUT}, warm dusk light, his eyes glinting under the hood"),
 ("08c_sadhu", f"{SADHU} standing outside a hut at dusk, on the wall behind him his shadow grows into a huge ten-headed crowned demon silhouette, ominous red light"),
 ("09a_abduction", f"{RAVANA} towering in front of {HUT}, crown glowing, {SITA} recoiling in fear, blood-red sky, wind whipping dust and leaves"),
 ("09b_abduction", f"an ornate golden flying chariot shaped like a temple soaring through a burning red sky above forests, {RAVANA} standing in it, a woman in a yellow sari struggling, her scarf trailing"),
 ("09c_abduction", "gold ornaments and flowers falling through a sunset sky toward the forest far below, clouds, no people"),
 ("10a_ashoka", "night view of the golden island city of Lanka, palaces glowing with oil lamps, ships in the harbor, dark ocean, moonlight, no people"),
 ("10b_ashoka", f"solo, {SITA} sitting sadly on the ground under a large ashoka tree with red-orange blossoms in a palace garden at night, dim lamps, dignified"),
 ("10c_ashoka", f"{RAVANA} standing in a moonlit palace garden speaking to {SITA} who sits under a tree looking away, a single glowing blade of grass on the ground between them"),
 ("11a_war", "a vast army of monkey warriors crossing a long bridge of floating stones over the ocean toward an island city, dramatic stormy sky, sunrise"),
 ("11b_war", f"epic battlefield, {RAM} releasing a blazing divine arrow at a giant crowned demon king who is falling, dust, smoke and fire, dramatic backlight"),
 ("12a_harsh", f"a solemn open-air assembly after a war under a grey overcast sky, crowds of monkey warriors and people, {RAM} standing stern on the left, {SITA} standing far apart on the right with her head bowed"),
 ("12b_harsh", f"solo, close-up portrait of {SITA} with tears in her eyes, head slightly bowed, cold blue-grey light, blurred crowd behind"),
 ("12c_harsh", f"solo, close-up portrait of {RAM}, stern and controlled face with hidden sorrow in his eyes, cold grey light"),
 ("13a_pyre", f"{LAK} with head bowed lighting a large wooden pyre, flames starting to rise, grey sky, silent crowd watching"),
 ("13b_pyre", f"solo, {SITA} standing before a roaring fire with palms joined in prayer, eyes closed, firelight on her face, serene and fearless"),
 ("13c_pyre", "a woman in a yellow sari seen from behind walking into a huge blazing fire, her silhouette against towering flames, embers rising"),
 ("14a_agni", f"{AGNI} rising from a giant fire, gently holding the hand of {SITA} who is unharmed, fire swirling around them, awe-struck crowd"),
 ("14b_agni", f"{AGNI} presenting {SITA} to {RAM} who steps forward, the fire behind them calming, warm golden light"),
 ("14c_agni", f"{RAM} and {SITA} standing together in warm golden light, calm, a crowd bowing behind them, smoke clearing"),
 ("15a_timeline", "a long ancient scroll unrolled on a wooden table with four small brass oil lamps along it, only the first lamp lit, dark background"),
 ("15b_timeline", "solo, an old Indian sage with a white beard writing verses on palm leaves by lamplight in a Himalayan hermitage, mist outside the window"),
 ("15c_timeline", "solo, an elderly Indian saint-poet with a shaved head, white beard and white clothes writing in a manuscript on the stone ghats of Varanasi at dawn, the Ganges river, boats and temples in mist"),
 ("16a_manas", f"{RAM} and {SITA} alone in a moonlit forest clearing in front of {HUT}, a small sacred fire burning between them, he speaks softly to her, secret intimate mood"),
 ("16b_manas", "close-up of a small sacred fire at night with glowing embers, a woman's hand with a gold bangle reaching toward it, moonlit hut blurred behind"),
 ("17a_into_fire", f"{SITA} glowing golden, stepping calmly into a small sacred fire at night and dissolving into light, moonlit forest clearing"),
 ("17b_into_fire", f"solo, {SHADOW} standing alone beside a dying fire in a moonlit forest clearing, a hut behind her"),
 ("18a_shadow_taken", f"an ornate golden flying chariot in a red sky, {RAVANA} standing in it beside {SHADOW}"),
 ("18b_shadow_taken", f"solo, {SITA} sitting peacefully in meditation inside a sphere of golden flames, safe and serene, divine light"),
 ("19a_manas_return", f"solo, {SHADOW} walking into a great fire, her blue body turning into ash and silver smoke"),
 ("19b_manas_return", f"solo, {SITA} glowing golden, stepping out of a great fire, radiant and untouched, flames parting around her"),
 ("20a_why", "the goddess Lakshmi with four arms seated on a huge pink lotus floating on still water, golden halo behind her, gold ornaments, red sari, divine light, temple painting style"),
 ("20b_why", "a huge dark shadowy demon hand reaching toward a glowing golden halo of light and recoiling as it burns, sparks, darkness versus light"),
 ("20c_why", "devotees singing in an old Indian temple at night, rows of oil lamps, a painting of Rama and Sita on the altar, warm devotional light"),
 ("21a_draupadi", f"solo, {SHADOW} meditating alone under an ancient tree on a mountain, snow peaks, cold blue dawn, dry leaves"),
 ("21b_draupadi", "a royal Vedic fire ritual in a palace courtyard, priests in white pouring ghee into a huge fire, flames rising high"),
 ("21c_draupadi", "solo, a dark-skinned regal young Indian woman with long loose black hair in a crimson and gold silk sari rising from a sacrificial fire, flames swirling around her, priests bowing"),
 ("22a_helen", "the walls of ancient Troy at dusk, hundreds of Greek warships on the beach, smoke from battle, a ghostly woman made of cloud and mist on the walls"),
 ("22b_helen", "ancient Greek soldiers in bronze armor fighting at the gates of Troy, dust and fire, dramatic sunset"),
 ("22c_helen", "solo, a beautiful ancient Greek woman with golden hair in a white chiton sitting safely in a temple garden in ancient Egypt, palm trees, the Nile, pyramids in the golden distance"),
 ("23a_two_sitas", f"solo, {SITA} standing alone before a huge fire with a strong resolute face, dark background, dramatic orange light"),
 ("23b_two_sitas", f"solo, {SITA} standing in soft golden divine light, serene and untouched, lotus petals floating around her"),
 ("23c_two_sitas", "two palm-leaf manuscripts side by side on a wooden table, the left one lit warm gold, the right one lit soft blue, candles, dark archive"),
 ("24a_outro", "close-up of hands tying an old palm-leaf manuscript closed with a red thread beside a flickering candle, dark library"),
 ("24b_outro", f"a glowing golden line drawn on the ground in front of {HUT} at dusk, mysterious and ominous, empty space on the right, no people"),
 ("thumb", f"split image, left half {SITA} in front of a roaring orange fire, right half {SHADOW} in icy blue darkness, both facing the viewer, empty space at the top"),
]

def main():
    global SHOTS, OUT
    limit = float(sys.argv[1]) * 60 if len(sys.argv) > 1 else 1e9
    only = set(sys.argv[2:])
    todo = [s for s in SHOTS if (not only or s[0] in only) and (only or not os.path.exists(os.path.join(OUT, s[0] + ".png")))]
    print(len(todo), "to generate", flush=True)
    if not todo: return
    torch.set_num_threads(8)
    pipe = StableDiffusionXLPipeline.from_pretrained("Lykon/dreamshaper-xl-lightning", dtype=torch.bfloat16, variant="fp16")
    pipe.scheduler = DPMSolverSDEScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
    pipe.set_progress_bar_config(disable=True)
    compel = CompelForSDXL(pipe)
    t0 = time.time()
    for i, (code, prompt) in enumerate(todo):
        if time.time() - t0 > limit: print("time limit, stopping", flush=True); break
        seed = int(os.environ.get("SEED", 0)) + sum(map(ord, code))
        neg = NEG + (", people, person, man, woman, human figure, character" if "no people" in prompt else "")
        c = compel(f"{prompt}, {STYLE}", negative_prompt=neg)
        t = time.time()
        im = pipe(prompt_embeds=c.embeds, pooled_prompt_embeds=c.pooled_embeds,
                  negative_prompt_embeds=c.negative_embeds, negative_pooled_prompt_embeds=c.negative_pooled_embeds,
                  width=1344, height=768, num_inference_steps=5, guidance_scale=2.0,
                  generator=torch.Generator().manual_seed(seed)).images[0]
        im.save(os.path.join(OUT, code + ".png"))
        print(f"{code} {time.time() - t:.0f}s ({i + 1}/{len(todo)})", flush=True)

if __name__ == "__main__":
    main()
