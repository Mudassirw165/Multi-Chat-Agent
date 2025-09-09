
from datetime import datetime


class Memory:
    def __init__(self):
        self.records = []  # each: {"time", "topic", "content", "agent"}

    def store(self, topic, content, agent="Coordinator", confidence=1.0, source="Local"):
        self.records.append({
            "time": datetime.now().isoformat(timespec="seconds"),
            "topic": topic.lower(),
            "content": content,
            "agent": agent,
            "confidence": confidence,
            "source": source
        })

    def search_topic(self, query):
        q = query.lower()
        hits = []
        for r in self.records:
            if q in r["topic"] or r["topic"] in q:
                hits.append(r)
        return hits

    def search_text(self, query):
        """Very naive keyword match over stored content."""
        q = query.lower()
        hits = []
        for r in self.records:
            if q in r["content"].lower():
                hits.append(r)
        return hits


class ResearchAgent:
    def __init__(self):
        # Tiny built-in KB (you can expand)
        self.kb = [
            {
                "topic": "neural networks",
                "title": "Neural Network Types",
                "content": "Common types: CNNs, RNNs, Transformers, MLPs.",
                "provenance": "kb:nn-types"
            },
            {
                "topic": "transformers",
                "title": "Attention Is All You Need",
                "content": "Transformers use self-attention; strong on long-range deps, but compute-hungry.",
                "provenance": "kb:attention"
            },
            {
                "topic": "reinforcement learning",
                "title": "RL Survey (Recent Trends)",
                "content": "Model-based RL, offline RL; challenges: sample inefficiency, stability.",
                "provenance": "kb:rl-survey"
            },
            {
                "topic": "optimization",
                "title": "ML Optimization Techniques",
                "content": "GD, SGD+momentum, RMSProp, Adam/AdamW; LR schedules (warmup, cosine).",
                "provenance": "kb:opt"
            },
        ]

    def simple_score(self, query, item):
        """Count how many query words appear in topic/title/content."""
        q_words = [w for w in query.lower().split() if w.isalpha()]
        hay = (item["topic"] + " " + item["title"] + " " + item["content"]).lower()
        hits = sum(1 for w in set(q_words) if w in hay)
        return hits / max(1, len(set(q_words)))

    def handle(self, query):
        scored = []
        for it in self.kb:
            s = self.simple_score(query, it)
            if s > 0:
                scored.append((it, s))
        scored.sort(key=lambda x: x[1], reverse=True)
        results = []
        for it, s in scored[:5]:
            results.append({
                "topic": it["topic"],
                "title": it["title"],
                "snippet": it["content"],
                "source": "MockKB",
                "provenance": it["provenance"],
                "score": round(s, 3)
            })
        confidence = round(0.4 + 0.1 * min(5, len(results)), 3) if results else 0.1
        return {"results": results, "confidence": confidence, "source": "MockKB"}


class AnalysisAgent:
    def handle(self, research_payload, instruction=""):
        items = research_payload.get("results", [])
        if not items:
            return {"summary": "No evidence to analyze.", "confidence": 0.5}

        # Short summary
        titles = [x["title"] for x in items]
        topics = sorted(set(x["topic"] for x in items))
        summary = []
        summary.append(f"Found {len(items)} items across topics: {', '.join(topics)}.")
        summary.append("Representative titles: " + ", ".join(titles[:5]) + ".")

        # Optional comparison (sorted by score)
        if any(k in instruction.lower() for k in ["compare", "vs", "versus"]):
            lines = ["Comparison (by relevance):"]
            for x in items:
                lines.append(f"- {x['title']} [{x['topic']}] score={x['score']}")
            summary.append("\n".join(lines))

        # Optional trade-offs via simple keywords
        text = " ".join(x["snippet"].lower() for x in items)
        tradeoffs = []
        if "transformer" in text:
            tradeoffs.append("Transformers: strong at long contexts; trade-off is higher compute/memory.")
        if "reinforcement learning" in text or "rl" in text:
            tradeoffs.append("RL: powerful for sequential decisions; challenges: sample inefficiency, stability.")
        if tradeoffs and any(k in instruction.lower() for k in ["trade", "pro", "con", "efficien", "cost"]):
            summary.append("Trade-offs:\n- " + "\n- ".join(tradeoffs))

        # Simple stats on scores
        scores = [x["score"] for x in items if isinstance(x.get("score"), (int, float))]
        if scores and any(k in instruction.lower() for k in ["avg", "mean", "sum", "stat", "score", "efficien"]):
            avg_s = sum(scores) / len(scores)
            summary.append(f"Scores: avg={avg_s:.3f}, max={max(scores):.3f}, min={min(scores):.3f}.")

        text_out = "\n".join(summary)
        conf = 0.7 + 0.05 * min(6, len(items))
        return {"summary": text_out, "confidence": round(min(0.95, conf), 3)}


class Coordinator:
    def __init__(self):
        self.memory = Memory()
        self.research = ResearchAgent()
        self.analysis = AnalysisAgent()

    def is_memory_query(self, q):
        q = q.lower()
        return any(x in q for x in ["what did we discuss", "previously", "earlier", "remember", "recall"])

    def is_complex(self, q):
        q = q.lower()
        return any(x in q for x in ["analy", "compare", "versus", "vs", "trade-off", "tradeoff", "summar"])

    def handle(self, user_query):
        trace = []
        # Memory-first path
        if self.is_memory_query(user_query):
            trace.append({"step": "plan", "plan": "Memory", "query": user_query})
            # try topic and text search
            hits = self.memory.search_topic(user_query) or self.memory.search_text(user_query)
            if hits:
                summary = f"(from memory) " + " ".join(h["content"] for h in hits[:1])
                trace.append({"step": "memory_search", "hits": len(hits)})
                return {"plan": "Memory", "query": user_query, "research": None, "summary": summary, "trace": trace}
            # fall back
            trace.append({"step": "memory_fallback"})
        # Decide plan
        plan = "Research -> Analysis" if self.is_complex(user_query) else "Research"
        trace.append({"step": "plan", "plan": plan, "query": user_query})

        # Research
        research_out = self.research.handle(user_query)
        trace.append({"step": "research", "count": len(research_out.get("results", []))})

        # Summary path
        if plan == "Research":
            titles = [r["title"] for r in research_out["results"][:5]]
            final_summary = "Found results: " + ", ".join(titles) if titles else "No results."
        else:
            analysis_out = self.analysis.handle(research_out, instruction="compare trade-offs avg")
            final_summary = analysis_out["summary"]
            trace.append({"step": "analysis", "confidence": analysis_out["confidence"]})

        # Store in memory
        topics = " ; ".join(sorted(set(r["topic"] for r in research_out.get("results", [])))) or "general"
        self.memory.store(topics, final_summary, agent="Coordinator", confidence=0.85, source="Pipeline")
        trace.append({"step": "memory_store", "topic": topics, "chars": len(final_summary)})

        return {"plan": plan, "query": user_query, "research": research_out, "summary": final_summary, "trace": trace}

if __name__ == "__main__":
    mgr = Coordinator()

    scenarios = [
        ("What are the main types of neural networks?", "simple"),
        ("Research transformer architectures, analyze their computational efficiency, and summarize key trade-offs.", "complex"),
        ("What did we discuss about neural networks earlier?", "memory"),
        ("Find recent papers on reinforcement learning, analyze their methodologies, and identify common challenges.", "multi-step"),
        ("Compare two machine-learning approaches and recommend which is better for our use case.", "collab"),
    ]

    for q, label in scenarios:
        out = mgr.handle(q)
        print("\n"+"="*80)
        print(f"SCENARIO: {label}\nPLAN: {out['plan']}\nQUERY: {out['query']}")
        if out.get("research"):
            print("\n-- RESEARCH --")
            for r in out["research"]["results"][:5]:
                print(f"- {r['title']} [{r['topic']}] score={r['score']} src={r['source']}")
        print("\n-- SUMMARY --")
        print(out["summary"])
        print("\n-- TRACE --")
        for step in out["trace"]:
            print(step)
