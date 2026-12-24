# keelyard o'sish rejasi (GROWTH)

Bu fayl ichki reja. Bu yerdagi hech narsa hali e'lon qilinmagan: postlar faqat qoralama.
`keelyard add` hali PyPI'da yo'q: postlar faqat yangi versiya chiqqandan keyin.
Raqamlar faqat o'lchanganlari (`bench/overhead.json`, `bench/vs_rtk_results.json`, `third_party/skills/REPORT.md`).

## 1. Kimga va nima uchun

Asosiy auditoriya: Claude Code, Codex yoki OpenCode ishlatadigan yosh dasturchilar, talabalar va IT Park rezidentlari.
Ularning og'rig'i: agent "tayyor" deydi, lekin testlar o'tmagan; bitta qadam hamma narsani buzadi; tokenlar tez tugaydi.
keelyard va'dasi bitta jumlada: **agent ishini isbotlaydi, istalgan qadamni bekor qilasan, tokenlar kamroq ketadi.**

## 2. README hero (taklif, inglizcha)

```markdown
**Your AI coding agent says "done". keelyard makes it prove it.**

Tests must pass before the agent can say done. Any step can be undone in one command.
Noisy output is trimmed before it eats your tokens. Works with Claude Code, Codex and OpenCode.

    pipx install keelyard && keelyard init

- Proof gate: no "done" without a passing test run
- Rewind: undo any agent step, even without git commits
- Fewer tokens: 50,621 tokens saved on 8 real commands (measured, bench/overhead.json)
- Add-ons: `keelyard add superpowers`, `context7`, `chrome-devtools`... opt-in, license-checked
```

### Demo GIF rejasi (20-25 soniya, `docs/demo/hero.sh` + asciinema + agg)

1. `keelyard init` (2 s): agentlar topildi, ulandi.
2. Agent testni o'chirib "done" deydi, proof gate to'xtatadi (6 s): qizil "not proven".
3. `keelyard rewind to 3` (4 s): o'chgan test qaytdi.
4. Testlar o'tdi, "proven" (4 s).
5. `keelyard add --list` (4 s): add-onlar va ularning token narxi.
6. Oxirgi kadr: `pipx install keelyard` va GitHub manzili (3 s).

Qoidalar: 100 ustun, katta shrift, har kadrda bitta g'oya, 2 MB dan kichik GIF, yorug' va qorong'i fon uchun tekshirish.

## 3. Telegram post qoralamalari (oddiy matn)

**Post 1 (tanishtiruv)**

```
keelyard nima?

AI agent (Claude Code, Codex, OpenCode) "tayyor" deydi, lekin testlar o'tmagan bo'ladi. keelyard shuni to'xtatadi:
1) agent testlar o'tmaguncha "done" deya olmaydi
2) agentning istalgan qadamini bitta buyruq bilan bekor qilasan
3) uzun loglar qisqartiriladi, tokenlar tejaladi

O'lchangan natija: 8 ta haqiqiy buyruqda 50 621 token tejaldi. keelyard o'zi sessiyaga taxminan 2 100 token qo'shadi, 4 ta shovqinli buyruqdan keyin o'zini oqlaydi.

Bepul, open source (Apache-2.0):
github.com/akobirjontulqinovfuture/keelyard
```

**Post 2 (add-onlar)**

```
Yangi: keelyard add

Bitta buyruq bilan mashhur skill va MCP'larni loyihangga qo'shasan:
keelyard add superpowers
keelyard add context7
keelyard add chrome-devtools

Hech narsa avtomatik qo'shilmaydi. Har bir skill litsenziyasi tekshirilgan, litsenziyasi yo'q repolar faqat havola sifatida beriladi. keelyard remove sening o'zgartirgan fayllaringni o'chirmaydi.

Ro'yxat: keelyard add --list
```

**Post 3 (yordam so'rash)**

```
keelyard'ga birinchi PR qilmoqchimisan? "good first issue" belgili vazifalar tayyor: kichik, aniq, testlari bor. Qaysi birini olganingni izohda yoz, birga ko'rib chiqamiz.
github.com/akobirjontulqinovfuture/keelyard/issues
```

## 4. dev.to qoralamasi (inglizcha, e'lon qilinmagan; 1.4.0 PyPI'ga chiqqandan keyin)

Teglar: claudecode, ai, testing, opensource. Canonical URL: how-to/claude-code-stop-hook-run-tests sahifasi.

**Your Claude Code hook never sees a failing test. Mine didn't either.**

I maintain keelyard, an open-source tool that stops coding agents from saying "done" until the tests pass. This week
one scheduled CI run failed, then I could not reproduce it. Chasing it turned up a hole in my own gate.

The agent ran one command: `sed ... && pytest`. The edit broke the code, the tests failed, the agent said "Done." And
my gate let it through, because as far as it knew nothing had happened.

The reason: for a Bash command that exits non-zero, Claude Code does not send `PostToolUse`. It sends
`PostToolUseFailure`, with the output in `error` instead of `tool_response` (seen on 2.1.358). My hook listened only to
`PostToolUse`. So every red test run, the one thing a test gate exists to see, was invisible.

If you record test runs in a hook, register both events with the same matcher. And test your gate with a run that
fails, not only with one that passes.

If you only want the simple version, here is a tested Stop hook and what it misses: (havola)

If you want deleted-test detection, undo for any step, and the same thing on Codex and OpenCode:
`pipx install keelyard && keelyard init`. Apache-2.0, local, no telemetry. If it wrongly blocks you, open an issue.

## 5. Reddit qoralamalari (e'lon qilinmagan)

Har bir subreddit qoidasini avval o'qish; o'z loyihasini reklama qilish qoidasiga rioya qilish; bir kunda bittadan ko'p emas.

- **r/ClaudeAI**: "PSA: Claude Code hooks don't get PostToolUse for a failing Bash command, so test gates can miss red runs". Matn: muammo, 3 ta funksiya, o'lchangan raqamlar, cheklovlar, havola oxirida.
- **r/ChatGPTCoding** (Codex uchun): "Undo any Codex step without git commits". Rewind'ga urg'u, 20 soniyalik GIF.
- **r/opensource**: litsenziyaga hurmat bilan add-on tizimi haqida: qanday qilib MIT/Apache skill'lar attributsiya bilan, litsenziyasizlari faqat havola bilan.

## 6. "good first issue" ro'yxati (yaratish kerak)

1. `keelyard add --global`: add-onlarni foydalanuvchi darajasida o'rnatish (`~/.claude/skills`, `~/.agents/skills`).
2. `keelyard add --update`: pinned commit yangilanganda o'zgarmagan fayllarni yangilash.
3. `keelyard add --list` uchun `--kind skills|mcp|link` filtri.
4. Doctor: MCP add-on uchun buyruq (`npx`, `qmd`, `serena`) PATH'da bormi, tekshirish va hint berish.
5. `docs/guide/addons.md` ni o'zbek va rus tiliga tarjima qilish.
6. `bench/overhead.py` ga add-on startup tokenlarini qo'shish.
7. Windows: add-on skriptlarining bajariladigan bitini tekshiradigan test.
8. Yangi add-on taklifi shabloni (`.github/ISSUE_TEMPLATE/addon.yml`): repo, litsenziya, turi.
9. `keelyard add` uchun `--dry-run`.
10. OpenCode `.opencode/skills` va `.claude/skills` ikkalasida bir xil skill bo'lsa, doctor ogohlantirsin.

## 7. Maktab / IT Park workshop g'oyasi

**"AI agent bilan xavfsiz kod yozish" (90 daqiqa, 15-30 kishi)**

- 0-10: AI agentlar qanday xato qiladi (jonli misol: test o'chirildi, "tayyor" deyildi).
- 10-30: o'rnatish: `pipx install keelyard`, `keelyard init`, `keelyard selftest`.
- 30-60: amaliyot: kichik loyihaga (kalkulyator yoki Telegram bot) agent bilan funksiya qo'shish; proof gate va rewind'ni sinash.
- 60-75: `keelyard add superpowers` yoki `context7`: skill nima, token qanday tejaladi.
- 75-90: birinchi PR: har kim bitta "good first issue" tanlaydi, GitHub'da fork va PR jarayoni.

Kerak bo'ladi: internet, Python 3.11+, git, bepul agent (OpenCode + bepul model) yoki o'qituvchi ekranidan demo.
Natija o'lchovi: nechta kishi `keelyard selftest` ni o'tkazdi, nechta PR ochildi.

## 8. Nimani o'lchaymiz

GitHub yulduzlar va forklar, PyPI yuklashlar (pypistats), `good first issue` dan kelgan PR soni, workshop ishtirokchilari soni.
Har oy bir marta ko'rib chiqish; o'lchanmagan raqamni hech qayerda e'lon qilmaslik.

## 9. Awesome-list qoralamalari (PR ochilmagan, faqat matn)

Har bir ro'yxatning CONTRIBUTING qoidasini avval o'qish; ba'zilari faqat issue formasi orqali qabul qiladi. Bitta ro'yxatga bitta yozuv.

**punkpeye/awesome-mcp-servers** (bo'lim: Developer Tools; format: nom, til/joy belgilari, tavsif)

```markdown
- [akobirjontulqinovfuture/keelyard](https://github.com/akobirjontulqinovfuture/keelyard) 🐍 🏠 🍎 🪟 🐧 - Proof gate, rollback and output trimming for coding agents: blocks "done" until tests pass, undoes any agent step from a shadow git, trims noisy tool output. Works with Claude Code, Codex and OpenCode.
```

**hesreallyhim/awesome-claude-code** (odatda issue formasi orqali; bo'lim: Tooling / Hooks)

```text
Name: keelyard
URL: https://github.com/akobirjontulqinovfuture/keelyard
Category: Hooks / Tooling
Description: Claude Code hooks + MCP server that keep the session from ending until tests pass on the current files, snapshot every edit so any step can be rolled back (`keelyard rewind to <n>`), and trim noisy command output. Local only, Apache-2.0. Checked against a real Claude Code binary in CI.
```

**wong2/awesome-mcp-servers** va **appcypher/awesome-mcp-servers**

```markdown
- **[keelyard](https://github.com/akobirjontulqinovfuture/keelyard)** - Test-proof gate, rollback of agent steps and token-light tools (read_file, run_compact, find_symbol) for coding agents.
```

**e2b-dev/awesome-ai-agents** yoki **awesome-ai-devtools** (bo'lim: Coding agents / Developer tools)

```markdown
- [keelyard](https://github.com/akobirjontulqinovfuture/keelyard) - Makes Claude Code, Codex and OpenCode prove their work with a passing test run, rolls back any agent step, and trims token-heavy output. CLI + MCP server, local only.
```

**MCP Registry / Glama**: keelyard allaqachon `io.github.akobirjontulqinovfuture/keelyard` nomi bilan bor; yangi versiyadan keyin yangilash.

Qoida: raqam yozilsa, faqat `bench/overhead.json` dagi o'lchangan raqam. "Eng yaxshi", "birinchi" kabi so'zlar yo'q.
