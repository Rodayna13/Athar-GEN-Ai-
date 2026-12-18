from __future__ import annotations
import argparse
import csv
import json
import os
import sys
import time
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Optional


DEFAULT_PRICING: dict[str, dict[str, float]] = {
    "gpt-4o-mini":  {"input": 0.15, "output": 0.60, "cached_input": 0.075},
    "gpt-4o":       {"input": 2.50, "output": 10.00, "cached_input": 1.25},
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60, "cached_input": 0.10},
    "gpt-4.1":      {"input": 2.00, "output": 8.00, "cached_input": 0.50},
}

BASE_DIR = Path(__file__).resolve().parent
PRICING_FILE = BASE_DIR / "pricing.json"
LOG_FILE = BASE_DIR / "usage_log.jsonl"


def load_pricing(path: Path = PRICING_FILE) -> dict[str, dict[str, float]]:
    """Default table, overridden/extended by pricing.json if it exists."""
    pricing = {k: dict(v) for k, v in DEFAULT_PRICING.items()}
    if path.exists():
        try:
            pricing.update(json.loads(path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[warning] could not read {path.name}: {exc}", file=sys.stderr)
    return pricing


def find_price(model: str, pricing: dict) -> Optional[dict]:
    """Exact match first, then the longest prefix (e.g. 'gpt-4o-mini-2024-07-18')."""
    if model in pricing:
        return pricing[model]
    matches = [name for name in pricing if model.startswith(name)]
    return pricing[max(matches, key=len)] if matches else None


def calc_cost(model: str, prompt_tokens: int, completion_tokens: int,
              cached_tokens: int = 0, pricing: Optional[dict] = None) -> Optional[float]:
    """Cost in USD, or None if the model has no price entry."""
    price = find_price(model, pricing or load_pricing())
    if price is None:
        return None
    cached_tokens = min(cached_tokens, prompt_tokens)
    cached_rate = price.get("cached_input", price["input"])
    fresh = prompt_tokens - cached_tokens
    return (fresh * price["input"]
            + cached_tokens * cached_rate
            + completion_tokens * price["output"]) / 1_000_000


def count_tokens(messages: list[dict], model: str) -> tuple[int, bool]:
    """Approximate input tokens for a message list.
    Returns (tokens, is_exact). Uses tiktoken when available, else ~4 chars/token."""
    try:
        import tiktoken
        try:
            enc = tiktoken.encoding_for_model(model)
        except KeyError:
            enc = tiktoken.get_encoding("o200k_base")
        total = 3  # reply priming
        for m in messages:
            total += 3 + len(enc.encode(m.get("content", "")))
        return total, True
    except ImportError:
        chars = sum(len(m.get("content", "")) for m in messages)
        return chars // 4 + 4 * len(messages) + 3, False


  
@dataclass
class UsageRecord:
    timestamp: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cached_tokens: int
    cost_usd: Optional[float]
    latency_s: float
    prompt_preview: str = ""
    dry_run: bool = False


class UsageTracker:
    def __init__(self, log_path: Path = LOG_FILE):
        self.log_path = Path(log_path)

    def add(self, record: UsageRecord) -> None:
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")

    def load(self, include_dry_run: bool = False) -> list[UsageRecord]:
        if not self.log_path.exists():
            return []
        records = []
        for line in self.log_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rec = UsageRecord(**json.loads(line))
            except (json.JSONDecodeError, TypeError):
                continue  # skip corrupted lines
            if rec.dry_run and not include_dry_run:
                continue
            records.append(rec)
        return records

    def report(self, include_dry_run: bool = False, top: int = 5) -> str:
        recs = self.load(include_dry_run)
        if not recs:
            return "No usage recorded yet. Run `ask` or `chat` first."

        def money(x: float) -> str:
            return f"${x:,.6f}" if x < 0.01 else f"${x:,.4f}"

        n = len(recs)
        p_tok = sum(r.prompt_tokens for r in recs)
        c_tok = sum(r.completion_tokens for r in recs)
        cached = sum(r.cached_tokens for r in recs)
        total_tok = sum(r.total_tokens for r in recs)
        priced = [r for r in recs if r.cost_usd is not None]
        unpriced = n - len(priced)
        total_cost = sum(r.cost_usd for r in priced)
        avg_latency = sum(r.latency_s for r in recs) / n

        out: list[str] = []
        line = "=" * 64
        out += [line, "  API USAGE REPORT", line]
        first, last = recs[0].timestamp[:10], recs[-1].timestamp[:10]
        out.append(f"Period            : {first} -> {last}")
        out.append(f"Requests          : {n}")
        out.append(f"Input tokens      : {p_tok:,}  (cached: {cached:,})")
        out.append(f"Output tokens     : {c_tok:,}")
        out.append(f"Total tokens      : {total_tok:,}")
        out.append(f"Total cost (est.) : {money(total_cost)}")
        out.append(f"Avg per request   : {total_tok / n:,.0f} tokens | "
                   f"{money(total_cost / max(len(priced), 1))} | {avg_latency:.2f}s")
        if unpriced:
            out.append(f"[!] {unpriced} request(s) used a model with no price entry "
                       f"(add it to pricing.json); they are excluded from cost.")

        # per model
        by_model: dict[str, list[UsageRecord]] = defaultdict(list)
        for r in recs:
            by_model[r.model].append(r)
        out += ["", "BY MODEL", "-" * 64,
                f"{'model':<22}{'reqs':>6}{'input':>10}{'output':>10}{'cost':>14}"]
        for model, rs in sorted(by_model.items(),
                                key=lambda kv: -sum(r.cost_usd or 0 for r in kv[1])):
            cost = sum(r.cost_usd or 0 for r in rs)
            out.append(f"{model:<22}{len(rs):>6}{sum(r.prompt_tokens for r in rs):>10,}"
                       f"{sum(r.completion_tokens for r in rs):>10,}{money(cost):>14}")

        by_day: dict[str, list[UsageRecord]] = defaultdict(list)
        for r in recs:
            by_day[r.timestamp[:10]].append(r)
        out += ["", "BY DAY", "-" * 64,
                f"{'date':<14}{'reqs':>6}{'tokens':>12}{'cost':>14}"]
        for day in sorted(by_day)[-14:]:
            rs = by_day[day]
            out.append(f"{day:<14}{len(rs):>6}{sum(r.total_tokens for r in rs):>12,}"
                       f"{money(sum(r.cost_usd or 0 for r in rs)):>14}")

        out += ["", f"TOP {top} MOST EXPENSIVE REQUESTS", "-" * 64]
        for r in sorted(priced, key=lambda r: -r.cost_usd)[:top]:
            preview = r.prompt_preview.replace("\n", " ")[:34]
            out.append(f"{money(r.cost_usd):>12}  {r.total_tokens:>7,} tok  "
                       f"{r.model:<14} {preview}")

        days_active = len(by_day)
        if priced and days_active:
            per_day = total_cost / days_active
            out += ["", "PROJECTION (based on active days)", "-" * 64,
                    f"Average per active day : {money(per_day)}",
                    f"If used 30 days/month  : {money(per_day * 30)}"]

        tips = []
        if p_tok > 3 * max(c_tok, 1):
            tips.append("Input tokens are much larger than output. Shorten system prompts, "
                        "trim chat history, or send only the relevant context.")
        if cached == 0 and p_tok / n > 1000:
            tips.append("Long repeated prompts: put the static part first so provider "
                        "prompt-caching can discount it.")
        if priced:
            top_model = max(by_model, key=lambda m: sum(r.cost_usd or 0 for r in by_model[m]))
            share = sum(r.cost_usd or 0 for r in by_model[top_model]) / max(total_cost, 1e-12)
            if share > 0.8 and len(by_model) > 1:
                tips.append(f"{share:.0%} of spend is on '{top_model}'. Route simple tasks "
                            f"to a cheaper model.")
        if c_tok / n > 800:
            tips.append("Outputs are long. Use max_tokens or ask for concise answers.")
        if tips:
            out += ["", "OPTIMIZATION HINTS", "-" * 64] + [f"* {t}" for t in tips]
        out.append(line)
        return "\n".join(out)

    def export_csv(self, out_path: Path, include_dry_run: bool = False) -> int:
        recs = self.load(include_dry_run)
        fields = list(UsageRecord.__dataclass_fields__.keys())
        with Path(out_path).open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            for r in recs:
                w.writerow(asdict(r))
        return len(recs)


@dataclass
class ChatResult:
    text: str
    record: UsageRecord
    finish_reason: str = ""


class ChatClient:
    def __init__(self, model: str = "gpt-4o-mini", tracker: Optional[UsageTracker] = None,
                 base_url: Optional[str] = None, dry_run: bool = False,
                 pricing: Optional[dict] = None):
        self.model = model
        self.tracker = tracker or UsageTracker()
        self.dry_run = dry_run
        self.pricing = pricing or load_pricing()
        self._client = None
        if not dry_run:
            try:
                from openai import OpenAI
            except ImportError:
                sys.exit("Missing package. Run: pip install openai")
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                sys.exit("OPENAI_API_KEY is not set. Set it, or use --dry-run to test.")
            self._client = OpenAI(api_key=api_key,
                                  base_url=base_url or os.environ.get("OPENAI_BASE_URL"))

    def estimate(self, messages: list[dict], expected_output_tokens: int = 300) -> dict:
        """Pre-flight estimate of the cost of a request."""
        tokens, exact = count_tokens(messages, self.model)
        cost = calc_cost(self.model, tokens, expected_output_tokens, pricing=self.pricing)
        return {"input_tokens": tokens, "exact": exact,
                "expected_output_tokens": expected_output_tokens, "cost_usd": cost}

    def _fake_call(self, messages: list[dict]):
        time.sleep(0.2)
        text = "[dry-run] This is a simulated reply, no API call was made."
        p, _ = count_tokens(messages, self.model)
        c = len(text) // 4
        usage = SimpleNamespace(prompt_tokens=p, completion_tokens=c, total_tokens=p + c,
                                prompt_tokens_details=SimpleNamespace(cached_tokens=0))
        choice = SimpleNamespace(message=SimpleNamespace(content=text), finish_reason="stop")
        return SimpleNamespace(choices=[choice], usage=usage)

    def chat(self, messages: list[dict], **params) -> ChatResult:
        start = time.perf_counter()
        if self.dry_run:
            resp = self._fake_call(messages)
        else:
            resp = self._client.chat.completions.create(
                model=self.model, messages=messages, **params)
        latency = time.perf_counter() - start

        usage = resp.usage
        details = getattr(usage, "prompt_tokens_details", None)
        cached = (getattr(details, "cached_tokens", 0) or 0) if details else 0
        record = UsageRecord(
            timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            model=self.model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            cached_tokens=cached,
            cost_usd=calc_cost(self.model, usage.prompt_tokens, usage.completion_tokens,
                               cached, self.pricing),
            latency_s=round(latency, 3),
            prompt_preview=(messages[-1].get("content", "") or "")[:80],
            dry_run=self.dry_run,
        )
        self.tracker.add(record)
        choice = resp.choices[0]
        return ChatResult(choice.message.content or "", record, choice.finish_reason or "")



def fmt_cost(c: Optional[float]) -> str:
    return "n/a (no price for model)" if c is None else (f"${c:.6f}" if c < 0.01 else f"${c:.4f}")


def print_usage(rec: UsageRecord) -> None:
    print(f"\n  tokens: in={rec.prompt_tokens:,} out={rec.completion_tokens:,} "
          f"total={rec.total_tokens:,}"
          + (f" (cached {rec.cached_tokens:,})" if rec.cached_tokens else "")
          + f" | cost: {fmt_cost(rec.cost_usd)} | {rec.latency_s:.2f}s")


def cmd_ask(args) -> None:
    client = ChatClient(args.model, base_url=args.base_url, dry_run=args.dry_run)
    messages = []
    if args.system:
        messages.append({"role": "system", "content": args.system})
    messages.append({"role": "user", "content": args.prompt})

    est = client.estimate(messages)
    print(f"Pre-flight estimate: ~{est['input_tokens']:,} input tokens"
          f"{'' if est['exact'] else ' (rough, install tiktoken for accuracy)'}, "
          f"est. cost ~{fmt_cost(est['cost_usd'])} (assuming {est['expected_output_tokens']} output tokens)")
    params = {"temperature": args.temperature}
    if args.max_tokens:
        params["max_tokens"] = args.max_tokens
    result = client.chat(messages, **params)
    print("\n" + result.text)
    print_usage(result.record)


def cmd_chat(args) -> None:
    client = ChatClient(args.model, base_url=args.base_url, dry_run=args.dry_run)
    messages = [{"role": "system", "content": args.system}] if args.system else []
    session_tokens, session_cost = 0, 0.0
    print(f"Chat with {args.model}. Commands: /reset  /usage  /exit")
    while True:
        try:
            user = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            continue
        if user == "/exit":
            break
        if user == "/reset":
            messages = [m for m in messages if m["role"] == "system"]
            print("History cleared.")
            continue
        if user == "/usage":
            print(f"Session: {session_tokens:,} tokens, {fmt_cost(session_cost)}")
            continue
        messages.append({"role": "user", "content": user})
        try:
            result = client.chat(messages, temperature=args.temperature)
        except Exception as exc:  # network, auth, rate limit ...
            print(f"[error] {type(exc).__name__}: {exc}")
            messages.pop()
            continue
        messages.append({"role": "assistant", "content": result.text})
        print("\nai> " + result.text)
        print_usage(result.record)
        session_tokens += result.record.total_tokens
        session_cost += result.record.cost_usd or 0
    print(f"\nSession total: {session_tokens:,} tokens, {fmt_cost(session_cost)}")


def cmd_report(args) -> None:
    print(UsageTracker().report(include_dry_run=args.include_dry_run, top=args.top))


def cmd_export(args) -> None:
    n = UsageTracker().export_csv(Path(args.out), args.include_dry_run)
    print(f"Exported {n} record(s) to {args.out}")


def cmd_prices(_args) -> None:
    print(f"{'model':<18}{'input $/1M':>12}{'output $/1M':>13}{'cached $/1M':>13}")
    for m, p in load_pricing().items():
        print(f"{m:<18}{p['input']:>12.3f}{p['output']:>13.3f}{p.get('cached_input', p['input']):>13.3f}")
    print("\nPrices are examples; verify them on your provider's pricing page.")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Chat API client with token and cost tracking")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--model", default="gpt-4o-mini")
        p.add_argument("--system", help="optional system prompt")
        p.add_argument("--temperature", type=float, default=0.7)
        p.add_argument("--base-url", help="OpenAI-compatible endpoint")
        p.add_argument("--dry-run", action="store_true", help="simulate, no API call")

    p = sub.add_parser("ask", help="send one prompt")
    p.add_argument("prompt")
    p.add_argument("--max-tokens", type=int)
    common(p)
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("chat", help="interactive chat with history")
    common(p)
    p.set_defaults(func=cmd_chat)

    p = sub.add_parser("report", help="usage and cost report")
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--include-dry-run", action="store_true")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("export", help="export the log to CSV")
    p.add_argument("--out", default="usage_export.csv")
    p.add_argument("--include-dry-run", action="store_true")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("prices", help="show the price table")
    p.set_defaults(func=cmd_prices)
    return ap


if __name__ == "__main__":
    args = build_parser().parse_args()
    args.func(args)