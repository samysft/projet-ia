#!/usr/bin/env python3
import sys
from pathlib import Path


def parse_solution(solution_text):
    """
    Accepte :
    11111 -> 00110 -> 10111
    ou :
    11111 00110 10111
    """
    solution_text = solution_text.replace("->", " ")
    return [x.strip().strip('"') for x in solution_text.split() if x.strip()]


def extract_edge(line):
    """
    Extrait un arc depuis une ligne DOT :
    "11111" -> "00110";
    ou :
    "11111" -> "00110" [color=black];
    """
    stripped = line.strip()

    if "->" not in stripped:
        return None

    left, right = stripped.split("->", 1)

    source = left.strip().strip('"')

    target_part = right.split("[")[0]
    target_part = target_part.replace(";", "").strip()
    target = target_part.strip('"')

    return source, target


def highlight_solution(input_dot, output_dot, solution_path):
    solution_edges = set(zip(solution_path, solution_path[1:]))

    lines = Path(input_dot).read_text(encoding="utf-8").splitlines()
    output_lines = []

    for line in lines:
        edge = extract_edge(line)

        # Si ce n'est pas un arc, on garde la ligne telle quelle
        if edge is None:
            output_lines.append(line)
            continue

        source, target = edge

        # Si l'arc appartient à la solution : rouge
        if (source, target) in solution_edges:
            output_lines.append(
                f'  "{source}" -> "{target}" [color=red, penwidth=4];'
            )
        # Sinon : noir
        else:
            output_lines.append(
                f'  "{source}" -> "{target}" [color=black, penwidth=1];'
            )

    Path(output_dot).write_text("\n".join(output_lines) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) != 4:
        print("Usage:")
        print('python3 highlight_solution.py input.dot output.dot "11111 -> 00110 -> 10111"')
        sys.exit(1)

    input_dot = sys.argv[1]
    output_dot = sys.argv[2]
    solution_text = sys.argv[3]

    solution_path = parse_solution(solution_text)

    if len(solution_path) < 2:
        raise ValueError("La solution doit contenir au moins deux états.")

    highlight_solution(input_dot, output_dot, solution_path)

    print(f"Graphe solution généré : {output_dot}")


if __name__ == "__main__":
    main()