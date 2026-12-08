# Third-party material

This file lists the outside sources the `writing` plugin draws on.
The plugin's own files are MIT licensed.
Pattern names, reasons, fixes and examples taken from the sources below were rewritten in our own words.
Short fixed expressions are quoted as trigger strings, because they are what a reader has to match.

| Upstream | Licence | Commit read | Used in |
| --- | --- | --- | --- |
| <https://github.com/isatimur/de-slop> | MIT | `82215e42174f3dfc612c1499539073f1f47abda1` | `skills/copyedit/references/ai-tells.md` section 9, `ai-tells-de.md` section 7, `skills/write/references/document-tells.md` |
| <https://github.com/TravinDSO/myvoice-skill> | MIT | `cad3bd5011d2c0e219e45ab18ec26f21e859f4a5` | the same three files |
| <https://github.com/yetone/kill-ai-slop> | Apache-2.0 | `f6e2ae32b30443ec7bd0da4da971ee18d8f8ffcb` | the same three files, copy-related tells only |
| <https://github.com/jhuse25/anti-slop-design-skills> | MIT | `cf80583a273becde1c212bb1a2a0d133142381f5` | `skills/write/references/document-tells.md` |

Nothing from <https://github.com/illien-dev/quiron> is included, because it is AGPL-3.0.

## Dependencies run at check time

The plugin depends on `de-slop`, `anti-slop-design-skills`, `quiron`, `kill-ai-slop` and `my-voice`, each pinned in the marketplace file.
They keep their own licences, and none of their code is copied here.
