#!/usr/bin/env python3
from collections import deque

CAPACITY_3 = 3
CAPACITY_5 = 5

INITIAL_STATE = (0, 0)
FINAL_STATE = (3, 4)  # objectif choisi : S5 = 4, ici état 34


def next_states(state):
    """
    Génère les états accessibles depuis un état donné.

    État = (S3, S5)
    S3 = quantité dans le seau de 3 litres
    S5 = quantité dans le seau de 5 litres
    """
    s3, s5 = state
    results = set()

    # Remplir le seau de 3L
    results.add((CAPACITY_3, s5))

    # Remplir le seau de 5L
    results.add((s3, CAPACITY_5))

    # Vider le seau de 3L
    results.add((0, s5))

    # Vider le seau de 5L
    results.add((s3, 0))

    # Verser S3 -> S5
    amount = min(s3, CAPACITY_5 - s5)
    results.add((s3 - amount, s5 + amount))

    # Verser S5 -> S3
    amount = min(s5, CAPACITY_3 - s3)
    results.add((s3 + amount, s5 - amount))

    # Supprimer les transitions inutiles vers soi-même
    results.discard(state)

    return sorted(results)


def generate_reachable_graph():
    """
    Explore le graphe depuis l'état initial 00.
    Ne garde que les états réellement atteignables.
    """
    visited = set()
    transitions = set()
    queue = deque()

    visited.add(INITIAL_STATE)
    queue.append(INITIAL_STATE)

    while queue:
        state = queue.popleft()

        for nxt in next_states(state):
            transitions.add((state, nxt))

            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    return sorted(visited), sorted(transitions)


def write_xml(filename, transitions):
    """
    Écrit le fichier XML au format Talos.
    """
    with open(filename, "w", encoding="UTF-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n')
        f.write('<instance format="Talos">\n\n')

        f.write('  <values>\n')
        f.write('    <valmatrix id="transitions">\n')

        for from_state, to_state in transitions:
            values = list(from_state) + list(to_state)
            f.write('      <data>' + ' '.join(map(str, values)) + '</data>\n')

        f.write('    </valmatrix>\n')
        f.write('  </values>\n\n')

        f.write('  <variables>\n')

        # État initial : les deux seaux sont vides
        f.write('    <var id="iS3">0</var>\n')
        f.write('    <var id="iS5">0</var>\n')

        # État final choisi : S3 = 3, S5 = 4
        # Cet état respecte l'objectif : obtenir 4 litres dans le seau de 5L.
        f.write('    <var id="fS3">3</var>\n')
        f.write('    <var id="fS5">4</var>\n')

        f.write('    <var id="S3" type="int extensional">0 1 2 3</var>\n')
        f.write('    <var id="S5" type="int extensional">0 1 2 3 4 5</var>\n')

        f.write('    <vararray id="state">S3 S5</vararray>\n')
        f.write('    <vararray id="initial">iS3 iS5</vararray>\n')
        f.write('    <vararray id="final">fS3 fS5</vararray>\n')

        f.write('  </variables>\n\n')
        f.write('</instance>\n')


def state_to_str(state):
    return f"{state[0]}{state[1]}"


def main():
    print("Step 1: génération du graphe atteignable depuis 00...")
    states, transitions = generate_reachable_graph()

    print(f"Nombre d'états atteignables : {len(states)}")
    print("États atteignables :")
    for state in states:
        print(state_to_str(state))

    print()
    print(f"Nombre de transitions atteignables : {len(transitions)}")
    print("Transitions :")
    for from_state, to_state in transitions:
        print(f"{state_to_str(from_state)} -> {state_to_str(to_state)}")

    print()
    print("Step 2: écriture du fichier XML...")
    output_file = "dieHard.xml"
    write_xml(output_file, transitions)

    print(f"Fichier généré : {output_file}")
    print()
    print("État initial = 00")
    print("État final   = 34")
    print("Objectif     = obtenir 4 litres dans le seau de 5L")


if __name__ == "__main__":
    main()