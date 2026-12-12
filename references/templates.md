# Template catalog and scene fields

Every scene JSON has `template`, `duration` (s), optional `cursor`, `camera`, `callouts`, plus template fields. Times are seconds from scene start.
Shared (core.js):
- `cursor`: `[{t, x, y}]` or `[{t, target:"row:e7", click:true}]`. Targets resolve through the template's `anchor(name)`. Click draws a ripple and emits a `click` cue.
- `camera`: `[{t, z, x, y}]` keyframes (zoom z, centre x/y). Ease in-out between keys. Use target centres from anchors.
- `callouts`: `[{t0,t1,target,color,label,stroke,dim}]` highlight box with optional label; `dim` darkens everything else.
- Cues out: `<clip>.cues.json` lists `{t,type,note}` such as mail_ping, click, sms_sent, sms_received, typing_start, window_open, thumbnail_land, publish, count_land.

## gmail (1920x1080, light)
`emails[{id,from,subject,snippet,body,time,at,unread,star,label}]`, `inboxBase`, `totalBase`, `search{text,at}`, `scroll`, `order`, `open[{id,t0,t1}]`. Rows arrive at `at` (new rows push down, unread count updates). Anchors: `row:<id>`, `search`, `compose`.
## imessage (1080x1920 phone, light)
`contact{name,initials}`, `clock`, `dateLabel`, `timeLabel`, `messages[{from:"me"|"them", text, at, typeAt (me: types in the input bar until at), typingFrom (them: typing dots until at), readAt, readLabel}]`. Auto-scrolls. Anchors: `msg:<index>`, `input`, `send`.
## youtube_studio (1920x1080, theme light|dark)
`theme`, `channel{name}`, `video{filename}`, `title{text,at,cps}`, `description{text,at,cps}`, `thumb{src,filename,pickAt,selectAt,at}` (file picker opens at pickAt, row selected at selectAt, thumbnail lands at `at`; src relative to the scene file), `nextAt`, `steps[t1,t2,t3]`, `visibility{choice:"public|unlisted|private|schedule",at,date,time}`, `publishAt`. Anchors: `title`, `description`, `upload-thumb`, `custom-thumb`, `next`, `publish`, `filepick-file`, `filepick-open`, `vis-public`, `vis-private`, `schedule`, `preview`.
Details differ from live Studio in small ways (thumbnail slot layout, copy). Compare to a fresh screenshot before shipping a close-up.
## stat_card (1920x1080 motion graphic)
`kicker`, `value`, `of`, `label`, `sub`, `layout:"grid"|"ring"`, `at`, `dur`, `prefix`, `suffix`, `colors{bg,fg,accent,dim}`.

## runable_app (device 1440x900, shown on a 1080x1920 canvas)
The Runable app: sidebar, home with composer, plugins page with search, Google chooser and consent popup, toast, chat with a streaming reply. Fields, anchors and camera rules are in references/runable-reel.md; scripts/runable_reel.py writes this scene from a spec, so hand-write it only for a flow the spec cannot express.
## reel_overlay (1080x1920 overlay, render with --alpha)
`hooks[{t0,t1,text}]`, `chips[{t0,t1,n,text}]`, `prompt{t0,t1,lines[{at,text,cps}]}`, `cta{t0,t1,word,sub,avatar}`, `vo[{t0,t1,text}]`, `slots[{t0,t1,label,sub,rect?}]` (animatic only). Cues: hook_slam, chip_pop, typing_start, cta.

## Planned, not built
Instagram DM, WhatsApp, Slack, X post, Stripe/Venmo notification, Notion, Google Sheets, Shopify orders. Build them with references/new-template.md.
