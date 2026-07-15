# AI Support Assistant (Claude + Flask)

A drop-in chat assistant for a website. It answers visitor questions using a
**knowledge base file** you provide, so it stays on-topic and doesn't make
things up — the pattern clients ask for when they want "ChatGPT/Claude trained
on our business."

![chat screenshot](screenshot.png)
<!-- Run it, take a screenshot of the chat window, and save it as screenshot.png -->

## What it does

- Serves a clean chat web page (no build step, mobile-friendly)
- Sends the conversation to the Claude API and streams back grounded answers
- Answers **only** from `knowledge.md` — swap in any business's FAQ/policies and
  the bot speaks about that business
- Keeps conversation context so follow-up questions work
- Fails gracefully with clear errors (missing key, network issues)

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
# paste your Anthropic API key into .env
python app.py               # open http://localhost:5000
```

Try asking: *"What are your weekend hours?"*, *"Do you have oat milk?"*,
*"Can you cater an event?"*

## Make it yours / a client's

- **Knowledge base** — replace `knowledge.md` with real FAQ, policies, or docs.
- **Provider** — the `/chat` handler in `app.py` is the only place that calls the
  model. Swap in the OpenAI SDK and nothing else changes.
- **Deploy** — runs anywhere Python does (Render, Railway, a VPS). Add it to an
  existing site as an iframe or embed the chat widget.
- **Grow into full RAG** — for large document sets, add embeddings + a vector
  search step before the model call; the rest of the app stays the same.

## Tech

Python · Flask · Anthropic Claude API · vanilla JS front end

## Note

`.env` (your real API key) is git-ignored and never committed.
