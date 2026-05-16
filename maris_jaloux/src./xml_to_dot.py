#!/usr/bin/env python3
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def state_name(values):
    return "".join(values)


def xml_to_dot(xml_path, dot_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    transitions = root.find(".//valmatrix[@id='transitions']")
    if transitions is None:
        raise ValueError("Impossible de trouver <valmatrix id='transitions'> dans le XML.")

    edges = []
    nodes = set()

    for data in transitions.findall("data"):
        values = data.text.strip().split()

        if len(values) % 2 != 0:
            raise ValueError(f"Ligne invalide, nombre de valeurs impair : {data.text}")

        mid = len(values) // 2
        source = state_name(values[:mid])
        target = state_name(values[mid:])

        edges.append((source, target))
        nodes.add(source)
        nodes.add(target)

    with open(dot_path, "w", encoding="utf-8") as f:
        f.write("digraph MarisJaloux {\n")
        f.write('  rankdir=LR;\n')
        f.write('  node [shape=circle];\n\n')

        for node in sorted(nodes):
            f.write(f'  "{node}" [label="{node}"];\n')

        f.write("\n")

        for source, target in edges:
            f.write(f'  "{source}" -> "{target}";\n')

        f.write("}\n")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 xml_to_dot.py input.xml output.dot")
        sys.exit(1)

    xml_path = Path(sys.argv[1])
    dot_path = Path(sys.argv[2])

    xml_to_dot(xml_path, dot_path)
    print(f"Fichier DOT généré : {dot_path}")


if __name__ == "__main__":
    main()