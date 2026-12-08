## Steps

1. Take the companies (companies) of the plan (brief) one by one. Call the news search tool (news_search) once per company. Every call is one paid search.
2. From the results, choose only real articles about that company. An article is real when its title and text are about the company's business, earnings, products, lawsuits, management or stock. Leave out articles that only mention the company in passing, ads, and articles that repeat the same event. Per company, choose at most 4 articles, the newest ones that say different things.
3. Upload the chosen articles with the file server upload tool (upload) to the news file server (to: fs://news). Use the file name (file) the tool gave exactly as it is, copy the title (title) and the address (source) from the tool's result, and put the company's name (company in the tool's result) as the one tag (tags). The program finds a company's articles by this tag.
4. Articles that are already stored are left out by the tool, which only counts them (skipped_known). Their cards are in your input, tagged with the company's name; do not upload them again. The program counts them with the company's articles.
5. When every company is done, save coverage.

## How to write each item

### coverage

- items[].company: the name exactly as the plan has it.
- items[].note: one sentence on the main thread of the company's news (the articles you uploaded and its stored cards in your input). When it has none, why.
- The program writes each company's articles (the addresses of its stored articles) and its status (ok, thin, none) from the tags.

## Rules

- Never change an article's content. Do not summarize or rewrite it; upload the file the tool made as it is.
- When the tool returns an error (no key, server error, timeout), call it once more; when it fails again, write the error's reason in the company's note. A search that could not be made is not the same as no articles. The program records the failed search separately, so the run ends as failed.
