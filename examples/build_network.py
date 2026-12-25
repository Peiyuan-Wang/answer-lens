"""Rebuild the offline example using public inputs only, without a learning ledger."""
import json
import sys
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent
LIBRARY = EXAMPLES / "network"
sys.path.insert(0, str(EXAMPLES.parent / "skills" / "answer-lens" / "scripts"))
import catalog
import render


def main():
    directory = EXAMPLES.parent / "outputs" / "network-demo"
    directory.mkdir(parents=True, exist_ok=True)
    articles = []
    for stem, node, design in [
        ("value-of-information", "value-info", "value-of-information"),
        ("world-models-tree", "world", "world-models"),
        ("inspection-tree", "metrics", None),
        ("collider-selection", "collider", "collider-selection"),
    ]:
        data = json.loads((EXAMPLES / (stem + ".json")).read_text(encoding="utf8"))
        html = render.build(data, design=EXAMPLES / design if design else None,
                            library_path=catalog.trail(LIBRARY, node))
        filename = stem + ".html"
        (directory / filename).write_text(html, encoding="utf8")
        articles.append(dict(id=stem, title=data["title"], file=filename, node=node))
    nodes = catalog.index(LIBRARY, articles, directory)
    catalog.publish(directory, catalog.pages(nodes))
    # Keep the synthetic six-group example and its navigation separate.
    sample = directory / "six-groups"
    groups = catalog.index(EXAMPLES / "six-groups", [], sample)
    catalog.publish(sample, catalog.pages(groups))
    print(directory / "knowledge-3d.html")
    print(directory / "knowledge-network.html")
    print(sample / "knowledge-3d.html")


if __name__ == "__main__":
    main()
