# -*- coding: utf-8 -*-
"""Thaumonomicon の未訳調査。GTNH-Translations の daily-history/resources/<mod>/lang/en_US.lang と ja_JP/config/txloader/load/<mod>/lang/ja_JP.lang を files/<mod>.en.lang / .ja.lang に置いて実行する。"""
import os,re,sys,glob,collections
sys.stdout.reconfigure(encoding='utf-8')
def parse(fn):
    d={}
    for line in open(fn,encoding='utf-8-sig',errors='replace'):
        line=line.rstrip('\r\n')
        if '=' in line and not line.lstrip().startswith('#'):
            k,v=line.split('=',1); d[k.strip()]=v
    return d
PAT=re.compile(r'(^|\.)(tc\.research|research_(name|text|page)|tc\.research_category)|^TC_|thaumcraft.*research|\.research\.',re.I)
tot=collections.Counter(); unt=collections.Counter(); chars=collections.Counter()
for en in sorted(glob.glob('files/*.en.lang')):
    name=en[6:-8]; ja=parse(en[:-8]+'.ja.lang'); e=parse(en)
    for k,v in e.items():
        if not PAT.search(k): continue
        tot[name]+=1
        if k not in ja or ja[k]==v and re.search('[A-Za-z]{3}',v):
            unt[name]+=1; chars[name]+=len(v)
for n in sorted(tot,key=lambda n:-unt[n]):
    if tot[n]: print(f'{unt[n]:5d}/{tot[n]:5d} {chars[n]:7d}ch  {n}')
