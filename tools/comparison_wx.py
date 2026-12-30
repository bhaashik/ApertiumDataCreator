"""Restricted script comparison for upstream probes. Require wx(dev(word)) == word."""
import unicodedata

consonants=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह','kKgGfcCjJFtTdDNwWxXnpPbBmyrlvSRsh'))
other=dict(zip('अआइईउऊऋएऐओऔंःँ','aAiIuUqeEoOMHz'))
marks=dict(zip('ािीुूृेैोौ्','AiIuUqeEoO '))
def wx(s):
    s=unicodedata.normalize('NFD',s.replace('\u200b',''))
    result=''
    while s:
        c,s=s[0],s[1:]
        if c in consonants:
            result+=consonants[c]
            if s.startswith('़'):
                result+='Z';s=s[1:]
            if s and s[0] in marks:
                result+=marks[s[0]].strip();s=s[1:]
            else: result+='a'
        else: result+=other.get(c,c)
    return result

vowels=dict(zip('aAiIuUqeEoO','अआइईउऊऋएऐओऔ'))
signs={v:k for k,v in marks.items()}
letters={v:k for k,v in consonants.items()}
def dev(word):
    result=''
    pending=False
    for c in word:
        if pending and c in vowels:
            result+=signs.get(c,'')
            pending=False
        elif pending and c=='Z':
            result+='़'
        else:
            if pending: result+='्'
            pending=c in letters
            result+=letters.get(c,vowels.get(c,{'M':'ं','z':'ँ','H':'ः'}.get(c,c)))
    return result+('्' if pending else '')
