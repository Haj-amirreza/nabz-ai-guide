# nabz-ai-guide | نبض هوش

راهنمای تعاملی فارسی ابزارها، روش‌های دسترسی، قیمت‌ها، ریلز و شواهد هوش مصنوعی.

- [سایت اصلی](https://haj-amirreza.github.io/nabz-ai-guide/)
- [داده‌ها و صفحه بدون جاوااسکریپت برای AI](https://haj-amirreza.github.io/nabz-ai-guide/ai/)
- [API عمومی و فهرست دیتاست‌ها](https://haj-amirreza.github.io/nabz-ai-guide/api/v1/index.json)
- [OpenAPI](https://haj-amirreza.github.io/nabz-ai-guide/api/v1/openapi.json)
- [آفر و فعال‌سازی حساب‌ها: ایران، چین و جهان](https://haj-amirreza.github.io/nabz-ai-guide/ai/activation-offers.html)
- [Activation Offers JSON](https://haj-amirreza.github.io/nabz-ai-guide/api/v1/activation-offers.json)
- [ChatGPT Free Offer: روش‌ها و آگهی‌های بازار](https://haj-amirreza.github.io/nabz-ai-guide/ai/free-offers.html)
- [Free Offer JSON](https://haj-amirreza.github.io/nabz-ai-guide/api/v1/free-offers.json)
- [دایرکتوری هوش مصنوعی رایگان: پایه، سهمیه، تریال و محلی](https://haj-amirreza.github.io/nabz-ai-guide/ai/free-access.html)
- [Free AI JSON](https://haj-amirreza.github.io/nabz-ai-guide/api/v1/free-access.json)
- [RSS](https://haj-amirreza.github.io/nabz-ai-guide/rss.xml)
- [llms.txt](https://haj-amirreza.github.io/nabz-ai-guide/llms.txt)

## Public read-only data

The GitHub Pages API provides static JSON GET endpoints and CSV exports. Records preserve observation dates, price units, provenance and risk evidence; evidence completeness is **not** a probability of safety. External snapshots from OpenRouter and Models.dev update daily via GitHub Actions, independently of Nabz's editorially reviewed observations. A failed upstream refresh leaves the previous deployed build available. No account keys are required for reading the datasets.

## MCP (local stdio)

GitHub Pages is static; it cannot host a POST MCP endpoint. An actual local MCP adapter using the official Python SDK is included. Clone this repo and run:

```sh
uv run --with "mcp==1.29.0" python tools/nabz_mcp.py
```

[Compatible-client configuration and read-only tools](https://haj-amirreza.github.io/nabz-ai-guide/ai/#mcp). The adapter reads the public API and filters locally.

Models.dev snapshot attribution: [MIT license](https://github.com/anomalyco/models.dev/blob/dev/LICENSE); notice in the dataset directory.
