import json, math, os, urllib.request, datetime
U="samiahraf"; tok=os.environ.get("GH_TOKEN","")
def get(url):
    r=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json",**({"Authorization":f"Bearer {tok}"} if tok else {})})
    return json.load(urllib.request.urlopen(r))
repos=get(f"https://api.github.com/users/{U}/repos?per_page=100&type=owner")
own=[r for r in repos if not r["fork"]]
stars=sum(r["stargazers_count"] for r in own); forks=sum(r["forks_count"] for r in own)
prs=get(f"https://api.github.com/search/issues?q=author:{U}+type:pr")["total_count"]
issues=get(f"https://api.github.com/search/issues?q=author:{U}+type:issue")["total_count"]
since=(datetime.date.today()-datetime.timedelta(days=365)).isoformat()
commits=get(f"https://api.github.com/search/commits?q=author:{U}+committer-date:%3E={since}")["total_count"]
followers=get(f"https://api.github.com/users/{U}")["followers"]
def ecdf(x): return 1-2**(-x)
def lcdf(x): return x/(1+x)
pct=(1-(2*ecdf(commits/250)+3*ecdf(prs/50)+1*ecdf(issues/25)+4*lcdf(stars/50)+1*lcdf(followers/10))/11)*100
levels=[(1,"S"),(12.5,"A+"),(25,"A"),(37.5,"A-"),(50,"B+"),(62.5,"B"),(75,"B-"),(87.5,"C+"),(100,"C")]
rank=next(l for t,l in levels if pct<=t)
rows=[("Total Stars Earned",stars),("Total Commits (last year)",commits),("Total PRs",prs),("Total Issues",issues),("Total Forks",forks)]
items=""
for i,(k,v) in enumerate(rows):
    y=70+i*25
    items+=f'<text x="25" y="{y}" class="stat">{k}:</text><text x="290" y="{y}" class="stat bold">{v}</text>'
circ=2*math.pi*40; filled=circ*(100-pct)/100
svg=f'''<svg width="467" height="195" viewBox="0 0 467 195" fill="none" xmlns="http://www.w3.org/2000/svg" role="img">
<style>.header{{font:600 18px 'Segoe UI',Ubuntu,Sans-Serif;fill:#2f80ed}}.stat{{font:600 14px 'Segoe UI',Ubuntu,Sans-Serif;fill:#434d58}}.bold{{font-weight:700}}.rank{{font:800 24px 'Segoe UI',Ubuntu,Sans-Serif;fill:#434d58}}</style>
<rect x="0.5" y="0.5" width="466" height="194" rx="4.5" fill="#fffefe" stroke="#e4e2e2"/>
<text x="25" y="35" class="header">Sami Ahraf Nirob's GitHub Stats</text>
{items}
<circle cx="395" cy="105" r="40" stroke="#2f80ed" stroke-opacity="0.2" stroke-width="6" fill="none"/>
<circle cx="395" cy="105" r="40" stroke="#2f80ed" stroke-width="6" fill="none" stroke-linecap="round" stroke-dasharray="{filled:.1f} {circ:.1f}" transform="rotate(-90 395 105)"/>
<text x="395" y="114" text-anchor="middle" class="rank">{rank}</text>
</svg>'''
open("stats.svg","w").write(svg)
print(stars,commits,prs,issues,forks,rank,round(pct,1))
