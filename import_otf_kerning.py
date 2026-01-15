import json
import os
from fontTools.ttLib import TTFont

import json
import os
from fontTools.ttLib import TTFont

def get_glyph_id_map(gs2_path):
    with open(gs2_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def process_pair(gs2_in, otf_in, gs2_out):
    print(f"\nProcessing {os.path.basename(gs2_in)}...")
    if not os.path.exists(gs2_in):
        print(f"Skipping {gs2_in}: File not found.")
        return
    if not os.path.exists(otf_in):
        print(f"Skipping {otf_in}: File not found.")
        return

    gs2_data = get_glyph_id_map(gs2_in)
    gs2_kerning = gs2_data.get('kerning', {})
    
    font = TTFont(otf_in)
    # Extract cmap to map GlyphName -> Unicode
    cmap = font.getBestCmap() # {int_unicode: str_name}
    name_to_unicode = {v: k for k, v in cmap.items()}
    
    kerning_pairs = {} 
    
    # Try old 'kern' table first
    if 'kern' in font:
        kern_table = font['kern'].getkern(0)
        for (l, r), v in kern_table.items():
            kerning_pairs[(l, r)] = v

    # Extract GPOS
    if 'GPOS' in font:
        gpos = font['GPOS'].table
        if gpos.LookupList:
            for lookup in gpos.LookupList.Lookup:
                if lookup.LookupType == 2: # Pair Adjustment
                    for subtable in lookup.SubTable:
                        if subtable.Format == 1:
                            coverage = subtable.Coverage.glyphs
                            for i, first_glyph in enumerate(coverage):
                                pair_set = subtable.PairSet[i]
                                for pair_value_record in pair_set.PairValueRecord:
                                    second_glyph = pair_value_record.SecondGlyph
                                    value_rec = pair_value_record.Value1
                                    if value_rec and value_rec.XAdvance != 0:
                                        kerning_pairs[(first_glyph, second_glyph)] = value_rec.XAdvance
                                        
                        elif subtable.Format == 2:
                            class_def1 = subtable.ClassDef1.classDefs
                            class_def2 = subtable.ClassDef2.classDefs
                            class1_glyphs = {}
                            class2_glyphs = {}
                            for g, c in class_def1.items(): class1_glyphs.setdefault(c, []).append(g)
                            for g, c in class_def2.items(): class2_glyphs.setdefault(c, []).append(g)
                            for c1, class1_rec in enumerate(subtable.Class1Record):
                                for c2, class2_rec in enumerate(class1_rec.Class2Record):
                                    value_rec = class2_rec.Value1
                                    if value_rec and value_rec.XAdvance != 0:
                                        val = value_rec.XAdvance
                                        glyphs_left = class1_glyphs.get(c1, [])
                                        glyphs_right = class2_glyphs.get(c2, [])
                                        for l in glyphs_left:
                                            for r in glyphs_right:
                                                kerning_pairs[(l, r)] = val
    
    print(f"Extracted {len(kerning_pairs)} pairs from OTF.")
    
    updates = 0
    # Process pairs
    for (l_name, r_name), value in kerning_pairs.items():
        l_uni = name_to_unicode.get(l_name)
        r_uni = name_to_unicode.get(r_name)
        if l_uni is None or r_uni is None: continue
        
        l_hex = f"0x{l_uni:X}"
        r_hex = f"0x{r_uni:X}"
        
        # USE RAW HEX per user confirmation
        l_id_ref = l_hex
        r_id_ref = r_hex
        
        l_glyph_key = f"glyph-{l_hex}"
        r_glyph_key = f"glyph-{r_hex}"

        # Safety check: ensure glyphs exist in GS2 (via prefix or raw)
        if 'glyphs' in gs2_data:
            if l_glyph_key not in gs2_data['glyphs'] and f"{l_hex}" not in gs2_data['glyphs']: continue
            if r_glyph_key not in gs2_data['glyphs'] and f"{r_hex}" not in gs2_data['glyphs']: continue

        found = False
        for k_id, k_data in gs2_kerning.items():
            if l_id_ref in k_data.get('leftGroup', []) and r_id_ref in k_data.get('rightGroup', []):
                k_data['value'] = value
                found = True
                break
        
        if not found:
            new_id = f"kern-otf-{updates}"
            gs2_kerning[new_id] = {
                "leftGroup": [l_id_ref],
                "rightGroup": [r_id_ref],
                "value": value
            }
            updates += 1

    print(f"Merged {updates} new pairs into {gs2_out}.")
    with open(gs2_out, 'w', encoding='utf-8') as f:
        json.dump(gs2_data, f, indent=None, separators=(',', ':'))

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Import OTF kerning (GPOS) into a Glyphr Studio 2 (GS2) file.")
    parser.add_argument("gs2_input", help="Path to the input .gs2 file")
    parser.add_argument("otf_input", help="Path to the source .otf file")
    parser.add_argument("gs2_output", help="Path to save the output .gs2 file")
    
    args = parser.parse_args()
    
    process_pair(args.gs2_input, args.otf_input, args.gs2_output)

if __name__ == "__main__":
    main()
