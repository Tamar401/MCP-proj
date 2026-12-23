# MCP Weather Assistant

A chat assistant built on the **Model Context Protocol (MCP)**. A Python host connects GPT-4o to several MCP servers at once, so the model can look up live weather in the USA and in Israel by calling tools.

The goal of the project is to implement the MCP client and host layers directly, and to show how one host can route tool calls to multiple independent servers.

## How it works

```
User -> host.py (chat loop, GPT-4o)
          |-- MCPClient -> weather_USA.py     -> National Weather Service API
          |-- MCPClient -> weather_Israel.py  -> weather2day.co.il (Playwright)
```

1. The host starts each server as a subprocess and connects to it over stdio.
2. It collects the tools from all servers and prefixes each name with its server name, to avoid collisions.
3. GPT-4o chooses which tools to call. The host runs them on the right server and returns the results, until the model has a final answer.

## Tools

![The tools discovered on each MCP server](screenshot.png)

| Server | Tool | Purpose |
|---|---|---|
| USA | `get_alerts_in_USA(state)` | Active weather alerts for a two-letter state code |
| USA | `get_forecast_in_USA(latitude, longitude)` | Forecast for a location |
| Israel | `open_weather_forecast_israel()` | Opens the forecast site in a browser |
| Israel | `enter_weather_forecast_city_israel(city_name)` | Types a city into the search box |
| Israel | `select_weather_forecast_city_israel()` | Selects the first matching city |
| Israel | `extract_weather_forecast_data_israel()` | Reads the forecast from the page |

## Tech stack

Python 3.13, MCP Python SDK (FastMCP), OpenAI API, Playwright, httpx, uv

## Prerequisites

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/)
- An OpenAI API key

## Installation

```bash
git clone https://github.com/Tamar401/MCP-proj.git
cd MCP-proj
uv sync
uv run playwright install chromium
cp .env.example .env   # then add your OpenAI API key
```

## Usage

```bash
uv run host.py
```

Example questions:

- `Are there any weather alerts in CA?`
- `What is the forecast for Jerusalem?`

Type `quit` to exit. Questions about Israel open a visible browser window.

## Project structure

| File | Role |
|---|---|
| `host.py` | Chat loop, tool discovery and tool routing |
| `client.py` | Reusable MCP client over stdio |
| `weather_USA.py` | MCP server for the USA |
| `weather_Israel.py` | MCP server for Israel |

## Notes

- TLS certificate verification is turned off (`verify=False`) in `host.py` and `weather_USA.py`, to support a filtered network. Remove it when running on a regular network.
- The Israel server depends on the page structure of an external site, so a site change can break it.
