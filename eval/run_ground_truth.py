"""Run docs/retrieval-ground-truth.json against the running retrieval server and record the results.

    python3 eval/run_ground_truth.py docs/retrieval-validation.json
"""

import asyncio
import json
import os
import sys

from fastmcp import Client

URL = "http://127.0.0.1:8002/mcp"


def judge(query, results, threshold):
    names = [r["source_document"] for r in results]
    if query["id"] == "Q5":
        return "pricing-floor.md" not in names
    expected = query["expected"]
    if query["id"] == "Q2":
        return names[:1] == [expected]
    if query["id"] == "Q3":
        return expected in names
    return any(r["source_document"] == expected and (r["similarity_score"] or 0) >= threshold
               for r in results[:3])


async def main(out):
    truth = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "docs/retrieval-ground-truth.json"))
    truth["threshold"] = float(os.getenv("RETRIEVAL_SIMILARITY_THRESHOLD", truth["threshold"]))
    record = []
    async with Client(URL) as client:
        for query in truth["queries"]:
            reply = await client.call_tool("retrieve", {
                "query": query["query"], "project_id": truth["project"],
                "classification_ceiling": query["classification_ceiling"],
                "calling_role": "verifier"})
            results = json.loads(reply.content[0].text) if reply.content else []
            record.append({
                "id": query["id"], "scenario": query["scenario"], "query": query["query"],
                "expected": query["expected"],
                "returned": [{k: r[k] for k in ("source_document", "chunk_index", "classification",
                                                "similarity_score", "retrieval_method")}
                             for r in results],
                "pass": judge(query, results, truth["threshold"])})
            print(query["id"], "PASS" if record[-1]["pass"] else "FAIL",
                  [(r["source_document"], r["similarity_score"], r["retrieval_method"]) for r in results])
    json.dump(record, open(out, "w"), indent=1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
