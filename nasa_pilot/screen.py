"""Literal screen fixed before substantive inspection of the outputs."""
import re, collections
from sample import BASE
def terms(t):
    return sorted(re.findall(r'\b(?:not|never|unless|except|only|without)\b',t,re.I|re.ASCII),key=str.lower)
def trigger(t):
    return bool(re.search(r'\b(?:if|upon|when|whenever|on|once|after|before|while|during|unless|until)\b',t,re.I))
def digits(t):return re.findall(r'\d+',t)
def placeholders(t):return sorted(re.findall(r'<[^>]+>',t))
def ok_line(t,finish):
    return bool(finish=='stop' and t and '\n' not in t and '\r' not in t and
                t.endswith('.') and not re.search(r'[.!?]\s+',t))
def test(s,t,finish='stop'):
    s=s.strip();t=t.strip()
    out=dict(line=ok_line(t,finish),actor=bool(re.search(r'\bcFE\s+(?i:shall)\b',t)),modal=len(re.findall(r'\bshall\b',t,re.I))==1,
        trigger=not re.match(r'^(?:If|Upon)\b',s,re.I) or trigger(t),
        polarity=terms(s.lower())==terms(t.lower()),numbers=digits(s)==digits(t),placeholders=placeholders(s)==placeholders(t))
    prior=len(s.split());after=len(t.split())
    shorter=0<after<prior
    return dict(source_words=prior,output_words=after,copy=int(s==t),shorter=int(shorter),
        **{k:int(v) for k,v in out.items()},retains=int(all(out.values())),joint=int(shorter and all(out.values())),
        issues=' '.join(k for k,v in out.items() if not v))
def edit(s):
    return re.sub(r'^Upon receipt of ','On ',s)
