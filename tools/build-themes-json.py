import re,json,os,sys
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here)
sys.path.insert(0,here); from importlib import import_module; _m=import_module("themes-meta"); META=_m.META; BASE=getattr(_m,"BASE",{})
out=[]
for slug,(mood,desc) in META.items():
    s=open(f"{root}/themes/{slug}.yaml").read()
    g=lambda k:re.search(rf'^{k}:\s*"(#\w+)"',s,re.M).group(1)
    sec=lambda n:dict(re.findall(r'(\w+):\s*"(#\w+)"',re.search(rf'^  {n}:\n((?:    .+\n?)+)',s,re.M).group(1)))
    out.append(dict(slug=slug,name=re.search(r'^name:\s*(.+)',s,re.M).group(1).strip(),mood=mood,desc=desc,
      bg=g('background'),fg=g('foreground'),accent=g('accent'),cursor=g('cursor'),
      details=re.search(r'^details:\s*(\w+)',s,re.M).group(1),normal=sec('normal'),bright=sec('bright'),warp=s,**({'base':BASE[slug]} if slug in BASE else {})))
json.dump(out,open(f"{root}/site/themes.json","w"),ensure_ascii=False)
print(len(out),"themes")
