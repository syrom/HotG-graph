"""Structured-output model calls with two interchangeable backends.

HOTG_LLM_BACKEND=anthropic  (default) official SDK, needs ANTHROPIC_API_KEY
HOTG_LLM_BACKEND=pplx       Perplexity Computer sandbox SDK, no key needed

Each validated result is appended to a JSONL cache before it is used, so an
interrupted run resumes without paying twice.
"""
import asyncio
import hashlib
import json
import os

BACKEND = os.environ.get("HOTG_LLM_BACKEND", "anthropic")
EXTRACTION_MODEL = os.environ.get("HOTG_EXTRACTION_MODEL", "claude-sonnet-5-5")
SYNTHESIS_MODEL = os.environ.get("HOTG_SYNTHESIS_MODEL", "claude-sonnet-5-5")
CONCURRENCY = int(os.environ.get("HOTG_CONCURRENCY", "8"))  # calls in flight at once


def strict_schema(model_cls):
    """JSON schema with refs inlined and closed objects, as structured output needs."""
    root = model_cls.model_json_schema()
    defs = root.pop("$defs", {})

    def walk(n):
        if isinstance(n, list):
            return [walk(x) for x in n]
        if not isinstance(n, dict):
            return n
        if "$ref" in n:
            return walk(defs[n["$ref"].split("/")[-1]])
        props = n.get("properties")
        out = {k: walk(v) for k, v in n.items() if k not in ("default", "properties", "title")}
        if props is not None:
            out["properties"] = {k: walk(v) for k, v in props.items()}
            out["additionalProperties"] = False
            out["required"] = list(props)
        return out

    return walk(root)


class Backend:
    def __init__(self):
        if BACKEND == "pplx":
            from pplx.python.sdks import llm_api
            self.api = llm_api
            self.client = llm_api.LLMAPIClient(grpc_max_retries=0)
        else:
            import anthropic
            self.client = anthropic.AsyncAnthropic()

    async def call(self, model, prompt, model_cls, max_tokens):
        if BACKEND == "pplx":
            a = self.api
            convo = a.Conversation()
            convo.add_user(prompt)
            r = await self.client.messages.create(
                model=model.replace("-", "_"),
                identity=a.Identity(client=a.Client.ASI, use_case="pplx_sdk"),
                convo=convo,
                sampling_params=a.SamplingParams(max_tokens=max_tokens),
                retry_policy=a.RoundRobinRetryPolicy(rounds=1),
                structured_output_params=a.StructuredOutputParams(
                    response_format=a.ResponseFormat(name="result", schema=strict_schema(model_cls))),
            )
            if r.finish_reason != a.FinishReason.END_TURN:
                raise ValueError(f"incomplete reply: {r.finish_reason}")
            return model_cls.model_validate_json(r.text), str(getattr(r, "usage", ""))
        r = await self.client.messages.parse(
            model=model, max_tokens=max_tokens, output_format=model_cls,
            messages=[{"role": "user", "content": prompt}])
        if r.parsed_output is None:
            raise ValueError(f"incomplete reply: {r.stop_reason}")
        return r.parsed_output, str(r.usage)


def key_of(model, prompt, model_cls):
    raw = json.dumps([model, prompt, strict_schema(model_cls)], sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def run_jobs(stage, jobs, model, model_cls, logs, max_tokens=16000, concurrency=CONCURRENCY):
    """jobs: list of (id, prompt). Returns {id: validated model instance}."""
    logs.mkdir(parents=True, exist_ok=True)
    cache_file, tries_file = logs / f"{stage}.results.jsonl", logs / f"{stage}.attempts.jsonl"
    cache = {}
    if cache_file.exists():
        for line in cache_file.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            cache[row["key"]] = row["result"]
    done, todo = {}, []
    for jid, prompt in jobs:
        k = key_of(model, prompt, model_cls)
        if k in cache:
            done[jid] = model_cls.model_validate(cache[k])
        else:
            todo.append((jid, prompt, k))
    print(f"[{stage}] {len(done)} cached, {len(todo)} to run with {model}", flush=True)
    failed = {}

    async def main():
        backend = Backend()

        async def one(jid, prompt, k):
            with tries_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"id": jid, "key": k, "model": model}) + "\n")
            result, usage = await backend.call(model, prompt, model_cls, max_tokens)
            with cache_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"id": jid, "key": k, "model": model, "usage": usage,
                                    "result": result.model_dump()}, ensure_ascii=False) + "\n")
            done[jid] = result
            print(f"  {jid} ok", flush=True)

        if not todo:
            return
        await one(*todo[0])  # reject a bad request before fanning out
        queue = iter(todo[1:])

        async def worker():
            for item in queue:
                try:
                    await one(*item)
                except Exception as e:  # recorded and reported, never silently retried
                    failed[item[0]] = f"{type(e).__name__}: {e}"
                    print(f"  {item[0]} FAILED {failed[item[0]][:200]}", flush=True)
                    if len(failed) >= 5:
                        return

        await asyncio.gather(*[worker() for _ in range(concurrency)])

    asyncio.run(main())
    if failed or len(done) < len(jobs):
        raise RuntimeError(f"[{stage}] incomplete ({len(done)}/{len(jobs)}): {failed}")
    return done
