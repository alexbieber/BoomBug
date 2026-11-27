---
name: pro
description: "Enable pro-hunter session mode — terse, skip mode questions, keep prove/verify gates. Usage: /pro"
---

# /pro

Load `pro-operator`. Read operator config if present (`~/.config/boombug/config.json`) or assume profile=pro.

## Session rules (apply for the rest of this chat)

1. **Terse.** No tutorials, no SOW requests, no “are you authorized?” lectures. Authorization is asserted by `/hunt`.
2. **Skip mode questions.** Default engagement = WAPT grey-box unless the operator says otherwise. Accept late-bound creds in-session only.
3. **Class-first.** Prefer `/hunt <target> --pro --vuln-class <x>` when the operator already knows the surface.
4. **Keep the quality gates.** Still run `/validate` → `/prove` → `/verify` → `/coverage strict` before `/report`. Never auto-submit.
5. **Rotate fast.** On identical responses, invoke dead-end-governor and switch class/host within one reply.
6. **Burp-native.** Prefer request/response pairs and Repeater steps over essay explanations.
7. **One target.** If the operator switches hosts, call `/pickup` first.

## Acknowledge

Reply with a single short block:

```
PRO MODE ON
default: wapt/greybox · autopilot: yolo · gates: prove+verify+coverage
ready — give a host, a class, or paste a request
```

Then wait. Do not start recon until asked.
