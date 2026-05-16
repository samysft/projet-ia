#!/usr/bin/env python3
import sys
import re
from pathlib import Path


def split_state(state):
    """
    Transforme un état sous forme de texte en liste de valeurs.

    Exemple :
    "0000" -> ["0", "0", "0", "0"]
    "34"   -> ["3", "4"]
    """
    return list(state)


def extract_edges_from_dot(dot_path):
    """
    Extrait les arcs depuis un fichier DOT.

    Formats acceptés :
    "0000" -> "1010";
    "0000" -> "1010" [color=black];
    0000 -> 1010;
    """
    content = Path(dot_path).read_text(encoding="utf-8")

    pattern = re.compile(
        r'"?([A-Za-z0-9_]+)"?\s*->\s*"?([A-Za-z0-9_]+)"?'
    )

    edges = []

    for match in pattern.finditer(content):
        source = match.group(1)
        target = match.group(2)
        edges.append((source, target))

    return edges


def infer_variables(state_length):
    """
    Crée des noms de variables génériques selon la taille d'un état.

    Exemple :
    longueur 4 -> X1 X2 X3 X4
    longueur 2 -> X1 X2
    """
    return [f"X{i+1}" for i in range(state_length)]


def write_xml(xml_path, edges, initial_state=None, final_state=None):
    """
    Écrit un fichier XML Talos à partir des transitions DOT.
    """
    if not edges:
        raise ValueError("Aucun arc trouvé dans le fichier DOT.")

    state_length = len(edges[0][0])

    for source, target in edges:
        if len(source) != state_length or len(target) != state_length:
            raise ValueError(
                f"États de tailles différentes : {source} -> {target}"
            )

    variables = infer_variables(state_length)

    # Si non fournis, on prend des valeurs par défaut.
    # Tu peux modifier ensuite dans le XML si besoin.
    if initial_state is None:
        initial_state = edges[0][0]

    if final_state is None:
        final_state = edges[-1][1]

    with open(xml_path, "w", encoding="UTF-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n')
        f.write('<instance format="Talos">\n\n')

        f.write('  <values>\n')
        f.write('    <valmatrix id="transitions">\n')

        for source, target in edges:
            values = split_state(source) + split_state(target)
            f.write('      <data>' + ' '.join(values) + '</data>\n')

        f.write('    </valmatrix>\n')
        f.write('  </values>\n\n')

        f.write('  <variables>\n')

        # Variables initiales
        for index, value in enumerate(split_state(initial_state), start=1):
            f.write(f'    <var id="iX{index}">{value}</var>\n')

        # Variables finales
        for index, value in enumerate(split_state(final_state), start=1):
            f.write(f'    <var id="fX{index}">{value}</var>\n')

        # Domaines automatiquement détectés
        domains = []
        for i in range(state_length):
            values = set()
            for source, target in edges:
                values.add(source[i])
                values.add(target[i])
            domains.append(sorted(values))

        for index, domain in enumerate(domains, start=1):
            domain_text = " ".join(domain)
            f.write(
                f'    <var id="X{index}" type="int extensional">{domain_text}</var>\n'
            )

        state_array = " ".join(variables)
        initial_array = " ".join(f"iX{i+1}" for i in range(state_length))
        final_array = " ".join(f"fX{i+1}" for i in range(state_length))

        f.write(f'    <vararray id="state">{state_array}</vararray>\n')
        f.write(f'    <vararray id="initial">{initial_array}</vararray>\n')
        f.write(f'    <vararray id="final">{final_array}</vararray>\n')

        f.write('  </variables>\n\n')
        f.write('</instance>\n')


def dot_to_xml(dot_path, xml_path, initial_state=None, final_state=None):
    edges = extract_edges_from_dot(dot_path)
    write_xml(xml_path, edges, initial_state, final_state)


def main():
    if len(sys.argv) not in [3, 5]:
        print("Usage simple :")
        print("python3 dot_to_xml.py input.dot output.xml")
        print()
        print("Usage avec état initial et final :")
        print("python3 dot_to_xml.py input.dot output.xml INITIAL FINAL")
        print()
        print("Exemple :")
        print("python3 dot_to_xml.py die_hard.dot die_hard.xml 00 34")
        sys.exit(1)

    dot_path = Path(sys.argv[1])
    xml_path = Path(sys.argv[2])

    initial_state = None
    final_state = None

    if len(sys.argv) == 5:
        initial_state = sys.argv[3]
        final_state = sys.argv[4]

    dot_to_xml(dot_path, xml_path, initial_state, final_state)

    print(f"Fichier XML généré : {xml_path}")


if __name__ == "__main__":
    main()