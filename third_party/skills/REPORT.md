# Skill compression report

Tokens: tiktoken `o200k_base`, all Markdown files in each bundled skill.
`startup` = frontmatter tokens of every SKILL.md: the only part an agent loads before a skill is used.

| pack | upstream | license | skills | before | after | saved | startup |
|-|-|-|-|-|-|-|-|
| agent-skills | addyosmani/agent-skills | MIT | 26 | 130949 | 130234 | 0.5% | 2265 |
| superpowers | obra/superpowers | MIT | 14 | 71393 | 71095 | 0.4% | 461 |
| context7 | upstash/context7 | MIT | 3 | 5046 | 5026 | 0.4% | 320 |
| nextjs | vercel/next.js | MIT | 6 | 40789 | 40739 | 0.1% | 602 |
| chrome-devtools | ChromeDevTools/chrome-devtools-mcp | Apache-2.0 | 8 | 17196 | 17091 | 0.6% | 493 |
| gemini | google-gemini/gemini-skills | Apache-2.0 | 4 | 28666 | 28606 | 0.2% | 385 |
| agents-cli | google/agents-cli | Apache-2.0 | 7 | 96418 | 95937 | 0.5% | 1435 |
| qmd | tobi/qmd | MIT | 1 | 4834 | 4820 | 0.3% | 114 |
| exa | exa-labs/exa-mcp-server | MIT | 2 | 2245 | 2245 | 0.0% | 109 |
| playwright | microsoft/playwright-cli | Apache-2.0 | 1 | 17273 | 17256 | 0.1% | 47 |
| **total** | | | | 414809 | 413049 | 0.4% | 6231 |

Compression is lossless by construction and by check (`tests/test_pack.py`), so it only removes layout.
The big saving is loading: until a skill is used, an agent reads only its name and description.
