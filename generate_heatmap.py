import json, os, random, urllib.request

USER = os.environ.get("GH_USER", "mohamedsaad136")
TOKEN = os.environ["GITHUB_TOKEN"]

QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req))
    if "errors" in d: raise SystemExit(d["errors"])
    return d["data"]["user"]["contributionsCollection"]["contributionCalendar"]

LV = {"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
cal = fetch()
total = cal["totalContributions"]
weeks = cal["weeks"]
active = {}
for c, w in enumerate(weeks):
    for day in w["contributionDays"]:
        l = LV[day["contributionLevel"]]
        if l: active[(c, day["weekday"])] = l

COLS, ROWS, S, G = len(weeks), 7, 12, 3
X0, Y0 = 30, 78
W = X0*2 + COLS*(S+G) - G
H = Y0 + ROWS*(S+G) + 30
random.seed(7)
lv = {0:"#1b1f2a",1:"#1e3a6e",2:"#2f5fb3",3:"#4a8cf0",4:"#8cc4ff"}
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="bg1"><stop offset="0" stop-color="#3b82f6" stop-opacity=".35"/><stop offset="1" stop-color="#3b82f6" stop-opacity="0"/></radialGradient>
<radialGradient id="bg2"><stop offset="0" stop-color="#a855f7" stop-opacity=".30"/><stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>
</defs>
<style>
.c{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .5s ease-out forwards}}
.a{{animation:pop .5s ease-out forwards,pulse 2.8s ease-in-out infinite}}
@keyframes pop{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:scale(1)}}}}
@keyframes pulse{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.7)}}}}
.b1{{animation:d1 9s ease-in-out infinite alternate}}
.b2{{animation:d2 11s ease-in-out infinite alternate}}
@keyframes d1{{to{{transform:translate(180px,20px)}}}}
@keyframes d2{{to{{transform:translate(-200px,-15px)}}}}
.t{{font-family:Segoe UI,Helvetica,Arial,sans-serif}}
</style>
<ellipse class="b1" cx="150" cy="40" rx="220" ry="70" fill="url(#bg1)"/>
<ellipse class="b2" cx="{W-150}" cy="{H-20}" rx="220" ry="70" fill="url(#bg2)"/>
<text class="t" x="{X0}" y="38" fill="#fff" font-size="24" font-weight="700">Contribution Activity</text>
<text class="t" x="{X0}" y="58" fill="#9aa4b5" font-size="12">{total} contributions in the last year</text>
<text class="t" x="{W-X0-130}" y="36" fill="#9aa4b5" font-size="10" text-anchor="end">Less</text>''']
for i in range(1,5):
    o.append(f'<rect x="{W-X0-124+(i-1)*14}" y="27" width="10" height="10" rx="2" fill="{lv[i]}"/>')
o.append(f'<text class="t" x="{W-X0-60}" y="36" fill="#9aa4b5" font-size="10">More</text>')
for c in range(COLS):
    for r in range(ROWS):
        l = active.get((c, r), 0)
        x, y = X0+c*(S+G), Y0+r*(S+G)
        d = round(c*0.03 + r*0.01, 2)
        cls = "c a" if l else "c"
        f = ' filter="url(#glow)"' if l else ''
        pd = round(random.uniform(0, 2.5), 2)
        sty = f'animation-delay:{d}s,{d+0.6+pd}s' if l else f'animation-delay:{d}s'
        o.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{S}" height="{S}" rx="2.5" fill="{lv[l]}"{f} style="{sty}"/>')
o.append('</svg>')
open("heatmap.svg", "w").write("\n".join(o))
