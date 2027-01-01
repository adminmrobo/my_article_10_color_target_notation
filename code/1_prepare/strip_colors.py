import re
C=r"(?:red|orange|yellow|green|blue|purple|pink|brown|black|white|gr[ae]y|beige|cream|ivory|navy|burgundy|maroon|crimson|scarlet|teal|turquoise|cyan|aqua|lavender|lilac|violet|magenta|fuchsia|peach|coral|salmon|tan|khaki|olive|mint|gold|golden|silver|silvery|bronze|charcoal|taupe|mustard|amber|rose|blonde|ash|indigo|camel|caramel|chestnut|mauve|plum|wine|rust|sage|emerald|sky-blue|off-white|oatmeal|terracotta|ochre|cobalt|azure|mocha|copper|reddish|bluish|greenish|pinkish|brownish|yellowish|purplish|greyish|grayish|monochrome|multicolou?red|colou?rful|rose-gold|blue-gr[ae]y|gr[ae]y-blue|brown-gr[ae]y|navy-black|sand|wheat|honey|cocoa|chocolate|espresso|cherry|berry|slate|denim-blue|neutral|earth-toned|two-tone|nude)s?"
M=r"(?:(?:very|light|dark|pale|deep|soft|bright|muted|pastel|warm|cool|rich|vibrant|dusty|dusky|faded|medium|off|ash|sky|royal|baby|forest|vivid|dark-toned|hot|mid|neon|slightly|steel|powder|olive|navy|rose|blush|creamy|icy|burnt|midnight)[ -])"
ONE=rf"{M}*{C}(?:-{C})*(?:[ -](?:colou?red|toned|tinted|hued))?"
SEQ=re.compile(rf"\b{ONE}(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s*/\s*|-and-|-or-|\s+){ONE})*\b(?!-)",re.I)
DROP=re.compile(r"\b(colou?rs?|palette|hues?|tones?|tonal|shades of)\b",re.I)
def strip(t):
    S=re.split(r'(?<=[.!?])\s+',t); out=[]; dropped=[]
    for s in S:
        if re.search(r"(main|dominant|overall|primary|color|colour)\s+(colou?rs?|palette|scheme)|palette|colou?rs (are|include)|dominat",s,re.I):
            dropped.append(s); continue
        out.append(s)
    t=' '.join(out); t=SEQ.sub('\x00',t)
    for _ in range(3):
        t=re.sub(r'\x00\s*,\s*(?=\S)','\x00 ',t); t=re.sub(r',\s*\x00\s+(?=[a-z])',', ',t) if False else t
    t=re.sub(r'\x00\s*',' ',t); t=re.sub(r'\s+',' ',t); t=re.sub(r'\s+([,.;:])',r'\1',t); t=re.sub(r',\s*,',',',t)
    t=re.sub(r'\b(a|an)\s+([aeiou])',lambda m:('An ' if m[1][0].isupper() else 'an ')+m[2],t,flags=re.I)
    t=re.sub(r'\b(a|an)\s+([^aeiou\s])',lambda m:('A ' if m[1][0].isupper() else 'a ')+m[2],t,flags=re.I)
    return t.strip(),dropped
_s=strip
PROT=[(r'\borange(s?)(?= slices?| juice|s\b|\s+(?:fruit|segments?)|[,.])',r'§OR\1'),(r'\b(and|with|of) mint\b(?= leaves|,|\.)?',r'\1 §MI'),(r'\brose(s?)\b(?= bush| petal|s\b| bloom|[,.])',r'§RO\1'),(r'\broses\b','§ROs'),(r'\bneutral(?= (?:expression|gaze|look|face|mood|demeanor))','§NE'),(r'\b(chocolate|cherry|berry|wine|coral|sand|wheat|honey|cocoa|espresso|plum|peach|silver|gold)(?=(?:s?[,.]| (?:glass|blossom|cake|tree|beach|cup|pie|tart|bar|drink|reef|mug)))',lambda m:'§'+m[1][0]+'%'+m[1][1:])]
def strip(t):
    t=re.sub(r"\b(?:is|in|are) (?:a )?(?:\w+ )?(?:mix|blend|combination) of (?=[a-z -]*(?:pink|blue|navy))",'is ',t)
    for a,b in PROT: t=re.sub(a,b,t)
    t,d=_s(t); t=t.replace('§OR','orange').replace('§MI','mint').replace('§RO','rose').replace('§NE','neutral'); t=re.sub(r'§(\w)%',r'\1',t)
    t=re.sub(r'\s*[—–]\s*[—–]\s*(?:with\b)?',lambda m:' with' if m[0].rstrip().endswith('with') else ' ',t); t=re.sub(r'—\s*—',' ',t)
    t=re.sub(r'—(?:one\s+)+—',' ',t); t=re.sub(r'\bpainted (?:in|with)(?: \w+)? hues\b','at dusk',t); t=re.sub(r'\bwith hues\b(?: in the sky)?','',t); t=re.sub(r'\bcasting hues\b','casting light',t)
    t=re.sub(r'\ba(?=[.,;])','',t); t=re.sub(r'\b(soft|warm|light|dark|bright|long|short|deep),\s+(?=(?:and\s+casting|sunlight|hair|glow|light\b|wooden))',r'\1 ',t); t=re.sub(r'\b(soft|warm|bright) and casting',r'\1, casting',t)
    t=re.sub(r'\ba calm, expression','a calm expression',t); t=re.sub(r'\b(one|another|other)[, ]+\1\b',r'\1',t)
    t=re.sub(r'\b(is|are|was) (?=styled|with|and|in\b)',r'\1 ',t); t=re.sub(r'\s+',' ',t); t=re.sub(r'\s+([,.;:])',r'\1',t); t=re.sub(r',\s*([.;])',r'\1',t)
    return t.strip(),d
