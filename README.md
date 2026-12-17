# nextop tutorials

Step-by-step projects for [nextop](https://pypi.org/project/nextop/), the framework for agentic workers. Each version folder holds the tutorials made for that nextop version, in English, Korean and Japanese; every tutorial pins the nextop it was tested with.

English | [한국어](README.ko.md) | [日本語](README.ja.md)

- Homepage: https://nextop.nextopologix.com
- YouTube (tutorial videos): https://www.youtube.com/@nextopologix

| Version | nextop | Tutorials |
|---|---|---|
| [`v0.5.0/`](v0.5.0/) (recommended) | 0.5.0 (`pip install nextop==0.5.0`) | [English](v0.5.0/en/), [Korean](v0.5.0/ko/), [Japanese](v0.5.0/ja/): the same five tutorials as 0.4.0, updated for nextop 0.5.0 (LLM server address in `.env`, a fixed paragraph check in tutorial 2, a higher call limit in tutorial 3) |
| [`v0.4.0/`](v0.4.0/) (for nextop 0.4.0 users) | 0.4.0 (`pip install nextop==0.4.0`) | [English](v0.4.0/en/), [Korean](v0.4.0/ko/), [Japanese](v0.4.0/ja/): hair salon booking chat, daily stock outlook mail, PDF to an A4 summary, link summary with MCP servers, PDF to a PowerPoint deck |

Start with [`v0.5.0/README.md`](v0.5.0/README.md) (keep [`v0.4.0/`](v0.4.0/) only if you run nextop 0.4.0). On Windows, run `setup.bat` in a tutorial folder: it installs that tutorial's libraries (with the pinned nextop) into `.venv` and creates `.env` from `.env.example`, where you put your own API key.

Benchmarks: [`benchmarks/v0.6.0/`](benchmarks/v0.6.0/) has the code and raw results of our report on nextop 0.6.0 (AgentDojo, MAFBench), to run again with your own model. The report: https://nextop.nextopologix.com/benchmark.html

## License

The tutorial files in this repository are under the [MIT License](LICENSE). The nextop platform they run on is a separate package with its own license (see [nextop on PyPI](https://pypi.org/project/nextop/)).
