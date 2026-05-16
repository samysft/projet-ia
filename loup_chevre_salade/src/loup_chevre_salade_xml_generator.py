#!/usr/bin/env python3

def is_valid_state(f, l, c, s):
    """
    Vérifie si un état est valide.

    Convention :
    0 = rive de départ
    1 = rive d'arrivée

    Variables :
    F = fermier / barque
    L = loup
    C = chèvre
    S = salade

    Contraintes :
    - le loup ne doit pas être seul avec la chèvre sans le fermier ;
    - la chèvre ne doit pas être seule avec la salade sans le fermier.
    """

    # Loup et chèvre ensemble sans fermier
    if l == c and f != c:
        return False

    # Chèvre et salade ensemble sans fermier
    if c == s and f != c:
        return False

    return True


def generate_valid_states():
    """
    Génère tous les états valides.
    Un état est représenté par : (F, L, C, S)
    """
    valid_states = []

    for f in [0, 1]:
        for l in [0, 1]:
            for c in [0, 1]:
                for s in [0, 1]:
                    if is_valid_state(f, l, c, s):
                        valid_states.append((f, l, c, s))

    return valid_states


def generate_transitions(valid_states):
    """
    Génère toutes les transitions valides.

    Le fermier change toujours de rive.
    Il peut traverser :
    - seul ;
    - avec le loup, si le loup est du même côté que lui ;
    - avec la chèvre, si la chèvre est du même côté que lui ;
    - avec la salade, si la salade est du même côté que lui.
    """
    transitions = []
    valid_states_set = set(valid_states)

    for state in valid_states:
        f, l, c, s = state

        # 1. Fermier traverse seul
        new_state = [f, l, c, s]
        new_state[0] = 1 - f
        new_tuple = tuple(new_state)

        if new_tuple in valid_states_set:
            transitions.append((state, new_tuple))

        # 2. Fermier traverse avec un élément du même côté que lui
        # Indices : 1 = L, 2 = C, 3 = S
        elements = [l, c, s]

        for index, element_position in enumerate(elements, start=1):
            if element_position == f:
                new_state = [f, l, c, s]

                # Le fermier change de rive
                new_state[0] = 1 - f

                # L'élément transporté change aussi de rive
                new_state[index] = 1 - new_state[index]

                new_tuple = tuple(new_state)

                if new_tuple in valid_states_set:
                    transitions.append((state, new_tuple))

    return transitions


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

        # État initial : tout le monde est sur la rive de départ
        f.write('    <var id="iF">0</var>\n')
        f.write('    <var id="iL">0</var>\n')
        f.write('    <var id="iC">0</var>\n')
        f.write('    <var id="iS">0</var>\n')

        # État final : tout le monde est sur la rive d'arrivée
        f.write('    <var id="fF">1</var>\n')
        f.write('    <var id="fL">1</var>\n')
        f.write('    <var id="fC">1</var>\n')
        f.write('    <var id="fS">1</var>\n')

        f.write('    <var id="F" type="int extensional">0 1</var>\n')
        f.write('    <var id="L" type="int extensional">0 1</var>\n')
        f.write('    <var id="C" type="int extensional">0 1</var>\n')
        f.write('    <var id="S" type="int extensional">0 1</var>\n')

        f.write('    <vararray id="state">F L C S</vararray>\n')
        f.write('    <vararray id="initial">iF iL iC iS</vararray>\n')
        f.write('    <vararray id="final">fF fL fC fS</vararray>\n')

        f.write('  </variables>\n\n')
        f.write('</instance>\n')


def main():
    print("Step 1: génération des états valides...")
    valid_states = generate_valid_states()

    print(f"Nombre d'états valides : {len(valid_states)} sur 16 états possibles")
    print("États valides :")
    for state in valid_states:
        print("".join(map(str, state)))

    print("\nStep 2: génération des transitions...")
    transitions = generate_transitions(valid_states)

    print(f"Nombre de transitions : {len(transitions)}")
    print("Transitions :")
    for from_state, to_state in transitions:
        print(
            "".join(map(str, from_state)),
            "->",
            "".join(map(str, to_state))
        )

    print("\nStep 3: écriture du fichier XML...")
    output_file = "loup_chevre_salade.xml"
    write_xml(output_file, transitions)

    print(f"Fichier généré : {output_file}")
    print()
    print("Convention utilisée :")
    print("0 = rive de départ")
    print("1 = rive d'arrivée")
    print("État initial = 0000")
    print("État final   = 1111")


if __name__ == "__main__":
    main()