#!/usr/bin/env python3
import sys
import re
import subprocess
from pathlib import Path


SECTIONS = {
    "VARIABLES:",
    "DOMAINS:",
    "INITIAL:",
    "FINAL:",
    "TRANSITIONS:",
    "OPTIMAL_SOLUTION:",
}


def read_section(lines, section_name):
    header = section_name.upper() + ":"
    result = []
    inside = False

    for line in lines:
        clean = line.strip()

        if clean.upper() == header:
            inside = True
            continue

        if inside and clean.upper() in SECTIONS:
            break

        if inside and clean:
            result.append(clean)

    return result


def parse_solution(line):
    return [part.strip() for part in line.split("->") if part.strip()]


def parse_llm_output(input_file):
    text = Path(input_file).read_text(encoding="utf-8")
    lines = text.splitlines()

    variables_section = read_section(lines, "VARIABLES")
    domains_section = read_section(lines, "DOMAINS")
    initial_section = read_section(lines, "INITIAL")
    final_section = read_section(lines, "FINAL")
    transitions_section = read_section(lines, "TRANSITIONS")
    solution_section = read_section(lines, "OPTIMAL_SOLUTION")

    if not variables_section:
        raise ValueError("Section VARIABLES manquante.")
    if not domains_section:
        raise ValueError("Section DOMAINS manquante.")
    if not initial_section:
        raise ValueError("Section INITIAL manquante.")
    if not final_section:
        raise ValueError("Section FINAL manquante.")
    if not transitions_section:
        raise ValueError("Section TRANSITIONS manquante.")
    if not solution_section:
        raise ValueError("Section OPTIMAL_SOLUTION manquante.")

    variables = variables_section[0].split()

    domains = {}
    for line in domains_section:
        if ":" not in line:
            raise ValueError(f"Ligne de domaine invalide : {line}")

        var, values = line.split(":", 1)
        var = var.strip()
        values = values.replace("{", "").replace("}", "").replace(",", " ")
        domains[var] = values.split()

    initial = initial_section[0].strip()
    final = final_section[0].strip()

    transitions = []
    for line in transitions_section:
        if "->" not in line:
            continue

        source, target = line.split("->", 1)
        transitions.append((source.strip(), target.strip()))

    optimal_solution = parse_solution(solution_section[0])

    return variables, domains, initial, final, transitions, optimal_solution


def validate_data(variables, domains, initial, final, transitions, optimal_solution):
    state_length = len(variables)

    if len(initial) != state_length:
        raise ValueError(f"INITIAL invalide : {initial}")

    if len(final) != state_length:
        raise ValueError(f"FINAL invalide : {final}")

    for var in variables:
        if var not in domains:
            raise ValueError(f"Domaine manquant pour la variable {var}")

    for source, target in transitions:
        if len(source) != state_length or len(target) != state_length:
            raise ValueError(f"Transition invalide : {source} -> {target}")

    if not optimal_solution:
        raise ValueError("OPTIMAL_SOLUTION vide.")

    if optimal_solution[0] != initial:
        raise ValueError(
            f"OPTIMAL_SOLUTION doit commencer par {initial}, mais commence par {optimal_solution[0]}"
        )

    if optimal_solution[-1] != final:
        raise ValueError(
            f"OPTIMAL_SOLUTION doit finir par {final}, mais finit par {optimal_solution[-1]}"
        )

    transition_set = set(transitions)

    for source, target in zip(optimal_solution, optimal_solution[1:]):
        if (source, target) not in transition_set:
            raise ValueError(
                f"Arc de la solution absent de TRANSITIONS : {source} -> {target}"
            )


def state_to_values(state):
    return list(state)


def write_xml(output_xml, variables, domains, initial, final, transitions):
    with open(output_xml, "w", encoding="UTF-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n')
        f.write('<instance format="Talos">\n\n')

        f.write('  <values>\n')
        f.write('    <valmatrix id="transitions">\n')

        for source, target in transitions:
            values = state_to_values(source) + state_to_values(target)
            f.write('      <data>' + ' '.join(values) + '</data>\n')

        f.write('    </valmatrix>\n')
        f.write('  </values>\n\n')

        f.write('  <variables>\n')

        for var, value in zip(variables, state_to_values(initial)):
            f.write(f'    <var id="i{var}">{value}</var>\n')

        for var, value in zip(variables, state_to_values(final)):
            f.write(f'    <var id="f{var}">{value}</var>\n')

        for var in variables:
            domain_text = " ".join(domains[var])
            f.write(f'    <var id="{var}" type="int extensional">{domain_text}</var>\n')

        f.write(f'    <vararray id="state">{" ".join(variables)}</vararray>\n')
        f.write(f'    <vararray id="initial">{" ".join("i" + v for v in variables)}</vararray>\n')
        f.write(f'    <vararray id="final">{" ".join("f" + v for v in variables)}</vararray>\n')

        f.write('  </variables>\n\n')
        f.write('</instance>\n')


def write_dot_with_solution(output_dot, initial, final, transitions, optimal_solution):
    nodes = set()
    for source, target in transitions:
        nodes.add(source)
        nodes.add(target)

    solution_nodes = set(optimal_solution)
    solution_edges = set(zip(optimal_solution, optimal_solution[1:]))

    raw_name = Path(output_dot).stem
    graph_name = re.sub(r"[^A-Za-z0-9_]", "_", raw_name)

    with open(output_dot, "w", encoding="utf-8") as f:
        f.write(f"digraph {graph_name} {{\n")
        f.write("  rankdir=LR;\n")
        f.write("  node [shape=circle];\n\n")

        for node in sorted(nodes):
            if node == initial:
                f.write(f'  "{node}" [label="{node}", style=filled, fillcolor=lightgreen];\n')
            elif node == final:
                f.write(f'  "{node}" [label="{node}", style=filled, fillcolor=lightcoral];\n')
            elif node in solution_nodes:
                f.write(f'  "{node}" [label="{node}", style=filled, fillcolor=lightyellow];\n')
            else:
                f.write(f'  "{node}" [label="{node}"];\n')

        f.write("\n")

        for source, target in transitions:
            if (source, target) in solution_edges:
                f.write(f'  "{source}" -> "{target}" [color=red, penwidth=4];\n')
            else:
                f.write(f'  "{source}" -> "{target}" [color=black, penwidth=1];\n')

        f.write("}\n")


def generate_png(dot_file, png_file):
    subprocess.run(
        ["dot", "-Tpng", str(dot_file), "-o", str(png_file)],
        check=True
    )


def main():
    if len(sys.argv) != 5:
        print("Usage:")
        print("python3 llm_output_to_xml_dot.py input_llm.txt output.xml output.dot output.png")
        print()
        print("Exemple:")
        print("python3 llm_output_to_xml_dot.py llm_outputs/loup_chevre_salade_llm_output.txt loup_chevre_salade_from_llm.xml loup_chevre_salade_from_llm.dot loup_chevre_salade_from_llm.png")
        sys.exit(1)

    input_file = sys.argv[1]
    output_xml = sys.argv[2]
    output_dot = sys.argv[3]
    output_png = sys.argv[4]

    variables, domains, initial, final, transitions, optimal_solution = parse_llm_output(input_file)

    validate_data(
        variables,
        domains,
        initial,
        final,
        transitions,
        optimal_solution
    )

    write_xml(output_xml, variables, domains, initial, final, transitions)

    # IMPORTANT :
    # On génère UN SEUL DOT.
    # Ce DOT contient le graphe complet + la solution optimale en rouge.
    write_dot_with_solution(output_dot, initial, final, transitions, optimal_solution)

    generate_png(output_dot, output_png)

    print(f"XML généré : {output_xml}")
    print(f"DOT généré avec solution : {output_dot}")
    print(f"PNG généré avec solution : {output_png}")
    print("Solution optimale :")
    print(" -> ".join(optimal_solution))


if __name__ == "__main__":
    main()