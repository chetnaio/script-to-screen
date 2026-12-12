#!/usr/bin/env python3
"""App track for the YouTube reel: the Runable UI recreated (templates/runable_app.html) and animated beat by beat,
timed from beats.json (run make_scene.py first). 1080x1920, camera punches in on what each line talks about."""
import json
B = {b['id']: (b['t0'], b['t1']) for b in json.load(open('beats.json'))['beats']}
OV = json.load(open('scene_overlay.json'))
TOTAL = OV['duration']
P = OV['prompt']['lines']                      # same typing times as the overlay's prompt card

t_plug = B['s1'][0] + 1.25                     # click Plugins
t_home2 = B['s4'][1] - 0.6                     # click New task, "go back to the chat"
t_send = B['send'][0] + 0.6
S_CH = (B['output'][0] - 0.6, B['output'][1] - 0.4)   # reply streams during the no-VO output beat

reply = [
 {"type": "h", "text": "SEO title"},
 {"type": "p", "id": "title", "text": "Connect YouTube to Runable in 30 Seconds (Full Setup)", "tag": "53/60"},
 {"type": "h", "text": "Hooks for the first 3 seconds"},
 {"type": "li", "n": "1.", "text": "Your next YouTube description, written in one chat."},
 {"type": "li", "n": "2.", "id": "hook2", "text": "Stop writing YouTube descriptions by hand.", "tag": "Strongest"},
 {"type": "li", "n": "3.", "text": "I connected YouTube to Runable in 30 seconds. Here's how."},
 {"type": "p", "text": "Going with **#2**: it names the chore in the first four words."},
 {"type": "h", "text": "Description"},
 {"type": "p", "id": "desc", "text": "Stop writing YouTube descriptions by hand. In this video I connect YouTube to Runable in about 30 seconds: open Plugins, search YouTube, sign in with your channel and approve. Then one chat writes the SEO title, three hooks and this description."},
 {"type": "p", "text": "Comment YOUTUBE and I'll send you the full step-by-step guide."},
]

S = {
 "template": "runable_app", "canvas": {"w": 1080, "h": 1920}, "bg": "#0e0e12", "duration": TOTAL, "deviceRadius": 18,
 "user": {"name": "Chetna Sharma", "initial": "C", "avatarBg": "#3b5bdb"},
 "greeting": "Good evening, Chetna", "model": "Fable 5.2",
 "history": [{"title": "Weekly Shorts captions", "dot": "#d9a35b"}, {"title": "Creator brief: AI tools niche"}, {"title": "Thumbnail ideas for tutorials", "dot": "#3c8d4f"},
             {"title": "Podcast clip hooks", "dot": "#3c8d4f"}, {"title": "December newsletter draft"}, {"title": "Launch post for X and LinkedIn", "dot": "#d9a35b"},
             {"title": "Reel script: 3 AI tools", "dot": "#3c8d4f"}, {"title": "Competitor ad teardown"}, {"title": "Landing page copy test"}, {"title": "Comment reply drafts"}],
 "placeholder": "Build a one-page website and a 5-slide intro deck for a neighbourhood coffee shop: opening hours, a six-drink menu, and a contact button.",
 "screens": [
   {"t": 0, "s": "chat", "freeze": TOTAL},                 # hook: proof first, the finished reply
   {"t": B['setup'][0] - 0.1, "s": "home"},
   {"t": t_plug + 0.12, "s": "plugins"},
   {"t": t_home2 + 0.12, "s": "home", "placeholder": ""},
   {"t": t_send + 0.15, "s": "chat"}],
 "plugins": {"search": {"at": B['s2'][0] - 0.05, "text": "YouTube", "cps": 13}, "hover_at": B['s2'][0] + 0.7,
             "plus_at": B['s2'][1] - 0.45, "connected_at": B['s3'][1] - 0.5},
 "google": {"open_at": B['s2'][1] - 0.05, "account_at": B['s3'][0] + 0.85, "consent_at": B['s3'][0] + 1.3,
            "selectall_at": B['s3'][0] + 2.15, "continue_at": B['s3'][1] - 1.15, "close_at": B['s3'][1] - 0.6,
            "account": {"name": "Chetna Sharma", "initial": "C", "bg": "#1a73e8", "email": "name@channel.com"},
            "scopes": ["Manage your YouTube account", "See, edit and permanently delete your YouTube videos, ratings, comments and captions",
                       "Manage your YouTube videos", "View your YouTube account", "View YouTube Analytics reports for your YouTube content"]},
 "toast": {"t0": B['s3'][1] - 0.4, "t1": t_home2 - 0.1, "text": "YouTube connected"},
 "home": {"after": t_home2, "attach": {"name": "connect-youtube-final.mp4", "meta": "Video · 48 MB", "drag0": B['fun'][0] + 0.05, "drop": B['fun'][1] - 0.3, "upload": 0.8},
          "typing": [{"at": p['at'], "text": p['text'], "cps": p['cps']} for p in P], "send_at": t_send},
 "chat": {"title": "SEO title, hooks and description", "user": "\n".join(p['text'] for p in P),
          "attach": {"name": "connect-youtube-final.mp4", "meta": "Video · 48 MB"},
          "stream": list(S_CH), "reply": reply, "workLabel": "Writing", "doneLabel": "Done"},
}

# cursor: symbolic targets resolved by the template; click=true where the click lands
fun0, fun1 = B['fun']
S["cursor"] = [
 {"t": B['s1'][0] - 0.2, "x": 760, "y": 560, "o": 0}, {"t": B['s1'][0], "x": 760, "y": 560},
 {"t": t_plug - 0.05, "target": "nav:plugins", "dx": -40}, {"t": t_plug, "target": "nav:plugins", "dx": -40, "click": True},
 {"t": B['s2'][0] - 0.4, "target": "pl:search", "dx": -380}, {"t": B['s2'][0] - 0.25, "target": "pl:search", "dx": -380, "click": True},
 {"t": B['s2'][0] + 0.7, "x": 900, "y": 450},
 {"t": S['plugins']['plus_at'] - 0.12, "target": "pl:yt:plus"}, {"t": S['plugins']['plus_at'], "target": "pl:yt:plus", "click": True},
 {"t": S['google']['account_at'] - 0.15, "target": "g:account", "dx": -80}, {"t": S['google']['account_at'], "target": "g:account", "dx": -80, "click": True},
 {"t": S['google']['selectall_at'] - 0.15, "target": "g:selectall"}, {"t": S['google']['selectall_at'], "target": "g:selectall", "click": True},
 {"t": S['google']['continue_at'] - 0.15, "target": "g:continue"}, {"t": S['google']['continue_at'], "target": "g:continue", "click": True},
 {"t": S['plugins']['connected_at'] + 0.6, "x": 1010, "y": 500},
 {"t": t_home2 - 0.15, "target": "nav:newtask", "dx": -40}, {"t": t_home2, "target": "nav:newtask", "dx": -40, "click": True},
 {"t": fun0 - 0.05, "x": 1230, "y": 760}, {"t": fun0 + 0.15, "x": 1180, "y": 700},
 {"t": fun1 - 0.3, "x": 820, "y": 360}, {"t": B['p1'][0] + 0.05, "x": 840, "y": 380},
 {"t": B['p1'][0] + 0.35, "x": 860, "y": 400, "o": 0}, {"t": B['send'][0] - 0.2, "x": 1060, "y": 600, "o": 0},
 {"t": B['send'][0], "x": 1060, "y": 600}, {"t": t_send - 0.12, "target": "home:send"}, {"t": t_send, "target": "home:send", "click": True},
 {"t": t_send + 0.4, "x": 1100, "y": 560, "o": 0},
]

# camera: x,y = device point at canvas centre, z over the fit (1080/1440 = 0.75)
c = []
def cam(t, x, y, z): c.append({"t": round(t, 2), "x": x, "y": y, "z": z})
cam(0, 850, 430, 1.88); cam(B['hook'][1], 850, 450, 1.9)
cam(B['setup'][0] - 0.12, 850, 380, 2.0); cam(B['setup'][1], 850, 390, 2.1)
cam(B['s1'][0] + 0.4, 365, 300, 2.0); cam(t_plug + 0.1, 365, 300, 2.05)
cam(B['s2'][0] - 0.1, 640, 260, 2.0); cam(B['s2'][0] + 0.6, 640, 330, 2.05); cam(S['plugins']['plus_at'] - 0.1, 660, 420, 2.1)
cam(S['google']['open_at'] + 0.25, 850, 405, 2.4); cam(S['google']['close_at'], 850, 410, 2.45)
cam(S['plugins']['connected_at'] + 0.3, 640, 430, 2.1); cam(t_home2 - 0.5, 560, 420, 2.0)
cam(t_home2 + 0.15, 850, 560, 2.12); cam(B['p1'][0], 850, 580, 2.12); cam(B['send'][1], 850, 600, 2.12)
cam(t_send + 0.2, 850, 450, 1.88); cam(TOTAL, 850, 460, 1.9)
S["camera"] = c

S["callouts"] = [
 {"t0": B['s1'][0] + 0.45, "t1": t_plug + 0.1, "target": "nav:plugins", "color": "#ffe14a", "stroke": 4, "pad": 4},
 {"t0": B['s2'][0] + 0.9, "t1": S['plugins']['plus_at'] + 0.05, "target": "pl:yt:card", "color": "#ffe14a", "stroke": 4, "pad": 5, "radius": 20},
 {"t0": S['plugins']['connected_at'] + 0.1, "t1": t_home2 - 0.3, "target": "pl:yt:plus", "color": "#ffe14a", "stroke": 4, "pad": 8, "radius": 18},
 {"t0": B['send'][0] + 0.1, "t1": t_send + 0.1, "target": "home:send", "color": "#ffe14a", "stroke": 4, "pad": 6, "radius": 26},
 {"t0": S_CH[0] + 0.9, "t1": TOTAL - 2.1, "target": "out:title", "color": "#ffe14a", "stroke": 4, "pad": 8, "radius": 12},
 {"t0": S_CH[0] + 2.0, "t1": TOTAL - 2.1, "target": "out:hook2", "color": "#ff0033", "stroke": 4, "pad": 8, "radius": 12},
]
json.dump(S, open('scene_app.json', 'w'), indent=1, ensure_ascii=False)
print('ok', TOTAL)

# overlay track for this cut: same chips/hooks/prompt card/CTA, but no placeholder slots (the app track fills them)
ov = dict(OV); ov["slots"] = []
json.dump(ov, open('scene_overlay_final.json', 'w'), indent=1, ensure_ascii=False)
