import argparse
import asyncio
from pathlib import Path
from .ingestion import ingest_repo
from .agents.structure_agent import StructureAgent
from .agents.ast_agent import ASTAgent
from .graph import Graph
from .obsidian_writer import ObsidianWriter
from .integrations.external_runner import run_external_extract
from .semantic import embed_texts, VectorStore


async def run_pipeline(repo_path: Path, out_dir: Path):
    files = ingest_repo(repo_path)
    graph = Graph()

    # run agents concurrently
    structure_agent = StructureAgent(graph)
    ast_agent = ASTAgent(graph)

    await asyncio.gather(
        structure_agent.run(files),
        ast_agent.run(files),
    )

    # try external extraction if available
    try:
        ext = run_external_extract(repo_path)
        if ext:
            # ext is a dict with nodes/edges; merge into our graph
            for n in ext.get("nodes", []):
                graph.add_node(n)
            for e in ext.get("edges", []):
                graph.add_edge(e.get("source"), e.get("target"), e.get("relation", ""))
    except Exception:
        pass

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "graph.json").write_text(graph.to_json())

    writer = ObsidianWriter(graph, out_dir)
    writer.write_vault()

    # build semantic index
    (out_dir / "embeddings").mkdir(parents=True, exist_ok=True)
    try:
        nodes = list(graph.to_dict().get("nodes", []))
        texts = []
        ids = []
        for n in nodes:
            nid = n.get("id")
            parts = [str(n.get("name", "")), str(n.get("type", "")), str(n.get("path", ""))]
            # attempt to inline file contents if path exists
            p = n.get("path")
            if p:
                try:
                    from pathlib import Path as _P
                    fp = (repo_path / p).resolve()
                    if fp.exists() and fp.is_file():
                        parts.append(fp.read_text(encoding="utf-8")[:4000])
                except Exception:
                    pass
            text = "\n".join([x for x in parts if x])
            texts.append(text)
            ids.append(nid)

        if texts:
            embs = embed_texts(texts)
            store = VectorStore(out_dir / "embeddings")
            store.add(ids, embs)
        else:
            # create empty store files
            VectorStore(out_dir / "embeddings")
    except Exception as exc:
        import sys as _sys
        print(f"[graphify] semantic index error: {exc}", file=_sys.stderr)


def main(argv=None):
    import sys as _sys
    args_list = argv if argv is not None else _sys.argv[1:]

    # simple subcommand support: `graphify query <out> <question>`
    if args_list and len(args_list) > 0 and args_list[0] == "query":
        from . import query as _query
        _query.main(args_list[1:])
        return

    # watch mode: `graphify watch <repo> <out> [--once]`
    if args_list and len(args_list) > 0 and args_list[0] == "watch":
        from .watch import watch_repo
        # args: watch repo out [--once]
        if len(args_list) < 3:
            print("Usage: graphify watch <repo> <out> [--once]")
            return
        repo = Path(args_list[1]).resolve()
        out = Path(args_list[2]).resolve()
        once = "--once" in args_list
        watch_repo(repo, out, once=once)
        return

    # install git hook: `graphify install-hook <repo> <out>`
    if args_list and len(args_list) > 0 and args_list[0] == "install-hook":
        from .hooks import install_git_hook
        if len(args_list) < 3:
            print("Usage: graphify install-hook <repo> <out>")
            return
        repo = Path(args_list[1]).resolve()
        out = Path(args_list[2]).resolve()
        hook = install_git_hook(repo, out)
        print(f"Installed git hook at {hook}")
        return

    # install GitHub workflow: `graphify install-workflow <repo> <out> [--branch=BR] [--schedule=CRON]`
    if args_list and len(args_list) > 0 and args_list[0] == "install-workflow":
        from .hooks import install_github_workflow
        if len(args_list) < 3:
            print("Usage: graphify install-workflow <repo> <out> [--branch=BR] [--schedule=CRON]")
            return
        repo = Path(args_list[1]).resolve()
        out = Path(args_list[2]).resolve()
        # parse optional flags
        branch = "main"
        schedule = None
        for a in args_list[3:]:
            if a.startswith("--branch="):
                branch = a.split("=", 1)[1]
            elif a.startswith("--schedule="):
                schedule = a.split("=", 1)[1]
        wf = install_github_workflow(repo, out, branch=branch, schedule=schedule)
        print(f"Installed GitHub workflow at {wf}")
        return

    # ingest raw data: `graphify ingest-raw <raw_dir> <out_dir>`
    if args_list and len(args_list) > 0 and args_list[0] == "ingest-raw":
        from .ingest_raw import ingest_raw
        if len(args_list) < 3:
            print("Usage: graphify ingest-raw <raw_dir> <out_dir>")
            return
        raw = Path(args_list[1]).resolve()
        out = Path(args_list[2]).resolve()
        manifest = ingest_raw(raw, out)
        print(f"Wrote manifest: {manifest}")
        return

    # compile wiki: `graphify compile-wiki <raw_out> <vault_out>`
    if args_list and len(args_list) > 0 and args_list[0] == "compile-wiki":
        from .compile_wiki import compile_wiki
        if len(args_list) < 3:
            print("Usage: graphify compile-wiki <raw_out> <vault_out>")
            return
        raw = Path(args_list[1]).resolve()
        vault = Path(args_list[2]).resolve()
        vault_path = compile_wiki(raw, vault)
        print(f"Wrote vault: {vault_path}")
        return

    # ask: `graphify ask <out> <question> [--k=N]`
    if args_list and len(args_list) > 0 and args_list[0] == "ask":
        from .ask import ask
        if len(args_list) < 3:
            print("Usage: graphify ask <out> <question> [--k=N]")
            return
        out = Path(args_list[1]).resolve()
        question = args_list[2]
        k = 3
        for a in args_list[3:]:
            if a.startswith('--k='):
                try:
                    k = int(a.split('=', 1)[1])
                except Exception:
                    pass
        res = ask(out, question, k=k)
        import json as _json
        print(_json.dumps(res, indent=2))
        return

    parser = argparse.ArgumentParser(prog="graphify")
    parser.add_argument("repo", help="Path to repository folder")
    parser.add_argument("out", help="Output folder for vault and graph.json")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    out = Path(args.out).resolve()

    asyncio.run(run_pipeline(repo, out))


if __name__ == "__main__":
    main()
