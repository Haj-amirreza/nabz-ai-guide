# Nabz Hoosh 10.5.53 — component review and compatibility

Existing site is standalone vanilla JS/CSS, no React migration. All new code original and dependency-free (existing runtime retained). No protected template code copied; only behavioral inspiration. Source snapshots and risk metrics unchanged.

| Reference | Source / verified terms | Decision |
|---|---|---|
| Liquid Glass | [repo MIT](https://github.com/bilalgursen/liquid-glass/blob/main/LICENSE); React/WebGL lenses | CSS surface tokens, optional bounded backdrop blur on chrome, flat fallback on older devices/reduced motion; no WebGL import |
| Dissolve | [demo](https://dissolve.rselmi.com/), [source](https://github.com/dissolve-ui/dissolve) MIT | short original opacity/transform removal, local bookmark state first, undo; not deleting records |
| Thinking Orbs | [SwiftUI MIT](https://github.com/haplollc/ThinkingOrbs), [original web](https://github.com/Jakubantalik/thinking-orbs) | 25 CSS dots for actual boot and local retrieval pending, error and reduced-motion states, pause hidden tab |
| Quix charts | [license](https://www.quixstudio.net/license); requested free charts page could not be retrieved; redistribution restricted | original count donut and grouped price bars, no invented financial history/volume |
| D3 Motion | [resources](https://d3motion.pro/resources), [EULA](https://d3motion.pro/license); redistributable HTML license not established | original press/opacity feedback, no source imports |
| Astryx | [MIT](https://github.com/meta/astryx/blob/main/LICENSE), [core README](https://github.com/meta/astryx/blob/main/packages/core/README.md), [root package](https://github.com/meta/astryx/blob/main/package.json); React 19+, TS, StyleX | semantic surface/text/border/focus tokens; no additional framework |
| DesignPass | [free component license MIT](https://www.designpass.dev/components/license); Pro separate | original CSS tactile button press, no heavy GPU layer |
| VibeFarsi | [MIT](https://github.com/TronIsHere/vibefarsiui/blob/main/LICENSE), [README](https://github.com/TronIsHere/vibefarsiui/blob/main/README.md); React/Tailwind | RTL logical styles, Persian/Arabic digits, local font; Gregorian ISO kept with Solar Hijri display. OTP/IBAN/calendar forms irrelevant |
| Bencho | [repo MIT](https://github.com/cabralorenzo/bencho/blob/main/LICENSE), [free donut](https://bencho.dev/blocks/budget-donut), [stacked bars](https://bencho.dev/blocks/stacked-bars); some controls Pro | implement independent donut and button legend, native keyboard/touch range; no paid code |
| Rare UI | [MIT + Commons Clause/attribution](https://github.com/swamimalode07/rare-ui/blob/main/LICENSE), [terms](https://www.rareui.com/terms) | visual status concept only, no copy/port |
| HyperUI | [MIT](https://github.com/markmead/hyperui/blob/main/LICENSE) | original responsive card/filter layouts; native CSS, no Tailwind bundle |
| Ant Design | [MIT](https://github.com/ant-design/ant-design/blob/master/LICENSE), [table patterns](https://ant.design/components/table/) | native semantic table, explicit sort, empty and reset |
| Velin | [MIT](https://github.com/taymakz/velin/blob/main/LICENSE), [admin package](https://github.com/taymakz/velin/blob/main/apps/admin/package.json); Next/React/Tailwind | separate filter state/model/render, no mock data injection or backend rewrite |

Budget cap in Explore/articles only for explicit 30-day Toman records, unknown terms and expired/unavailable excluded. Product slider uses selected variant/group only. Quote dashboard price rank/price spread is computed only for same selected service + explicit period + delivery; otherwise separate groups and no aggregate price comparison. No time series or trade volume exists; distribution is count of observations, not trust or live inventory. Data source includes dated ads, not validated purchases. Existing 447 narration metadata, 485 catalogue rows, 662 market observations, 68 seller observations untouched.

Performance: no newly bundled libraries, no new audio/media. CSS dots idle when view removed, hidden-tab pause, reduced-motion static, blur on small chrome only. Quote page embeds the same dated data for offline rendering; external links/font may use network if available, native font fallback otherwise. No physical target device performance claim; desktop/mobile viewport and interaction tests are separate from physical iPhone/Android tests.
