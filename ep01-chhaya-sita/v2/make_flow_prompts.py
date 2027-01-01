# Turns IMAGE_PROMPTS.md into FLOW_PROMPTS.txt: one complete, self-contained prompt per shot.
import re
md = open("IMAGE_PROMPTS.md", encoding="utf-8").read()
style = re.search(r"## STYLE block[^\n]*\n+> ([^\n]+)", md).group(1).strip()
chars = {m[0]: m[1].strip() for m in re.findall(r"- \*\*([A-Z][A-Z ]*[A-Z](?: \([a-z ]+\))?):\*\* ([^\n]+)", md)}
names = {"SHADOW SITA": "Shadow Sita", "RAVANA (disguised)": "Ravana", "RAVANA (true form)": "Ravana",
         "SITA": "Sita", "RAM": "Ram", "LAKSHMAN": "Lakshman", "AGNI": "Agni", "DRAUPADI": "Draupadi", "HELEN": "Helen"}
out = []
for code, text in re.findall(r"- \*\*([0-9a-z_]+)\*\* — (.+)", md):
    used = []
    for key in names:  # longest keys first (dict order), so SHADOW SITA is matched before SITA
        pat = re.escape(key) + (r"\b" if key[-1].isalpha() else "")
        if re.search(pat, text):
            used.append(key); text = re.sub(pat, names[key], text)
    desc = " ".join(f"{names[k]}: {chars[k].replace('SITA', 'Sita')}." for k in used)
    prompt = f"{text} {desc} Style: {style}. No text, no letters, no watermark."
    out.append(f"{code}\n{prompt.replace('  ', ' ')}\n")
open("FLOW_PROMPTS.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(out), "prompts")
