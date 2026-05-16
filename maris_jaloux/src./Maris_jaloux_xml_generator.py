#!/usr/bin/env python3

def is_valid_state(h1, w1, h2, w2):
    """
    Vérifie si un état respecte la règle des maris jaloux.

    Convention :
    0 = rive de départ
    1 = rive d'arrivée

    H1 = mari de W1
    H2 = mari de W2

    Règle :
    Une femme ne peut pas être avec un autre homme
    si son mari n'est pas présent sur la même rive.
    """

    # Vérification sur la rive de départ : valeur 0
    if w1 == 0:
        husband_present = (h1 == 0)
        other_man_present = (h2 == 0)

        if other_man_present and not husband_present:
            return False

    if w2 == 0:
        husband_present = (h2 == 0)
        other_man_present = (h1 == 0)

        if other_man_present and not husband_present:
            return False

    # Vérification sur la rive d'arrivée : valeur 1
    if w1 == 1:
        husband_present = (h1 == 1)
        other_man_present = (h2 == 1)

        if other_man_present and not husband_present:
            return False

    if w2 == 1:
        husband_present = (h2 == 1)
        other_man_present = (h1 == 1)

        if other_man_present and not husband_present:
            return False

    return True


def generate_valid_states():
    """
    Génère tous les états valides.

    Un état est :
    (H1, W1, H2, W2, B)

    B = position du bateau
    """
    valid_states = []

    for h1 in [0, 1]:
        for w1 in [0, 1]:
            for h2 in [0, 1]:
                for w2 in [0, 1]:
                    for boat in [0, 1]:
                        if is_valid_state(h1, w1, h2, w2):
                            valid_states.append((h1, w1, h2, w2, boat))

    return valid_states


def generate_transitions(valid_states):
    """
    Génère toutes les transitions possibles.

    Règles :
    - le bateau change toujours de rive ;
    - il transporte 1 ou 2 personnes ;
    - seules les personnes qui sont du même côté que le bateau peuvent bouger ;
    - l'état obtenu doit être valide.
    """
    transitions = []
    valid_states_set = set(valid_states)

    for state in valid_states:
        h1, w1, h2, w2, boat = state
        people = [h1, w1, h2, w2]

        # Personnes du même côté que le bateau
        available = []
        for index, person_position in enumerate(people):
            if person_position == boat:
                available.append(index)

        # Déplacement d'une personne
        for p in available:
            new_state = list(state)

            # La personne change de rive
            new_state[p] = 1 - new_state[p]

            # Le bateau change de rive
            new_state[4] = 1 - boat

            new_tuple = tuple(new_state)

            if new_tuple in valid_states_set:
                transitions.append((state, new_tuple))

        # Déplacement de deux personnes
        for i in range(len(available)):
            for j in range(i + 1, len(available)):
                p1 = available[i]
                p2 = available[j]

                new_state = list(state)

                # Les deux personnes changent de rive
                new_state[p1] = 1 - new_state[p1]
                new_state[p2] = 1 - new_state[p2]

                # Le bateau change de rive
                new_state[4] = 1 - boat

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
        # Convention : 0 = rive de départ
        f.write('    <var id="iH1">0</var>\n')
        f.write('    <var id="iW1">0</var>\n')
        f.write('    <var id="iH2">0</var>\n')
        f.write('    <var id="iW2">0</var>\n')
        f.write('    <var id="iB">0</var>\n')

        # État final : tout le monde est sur la rive d'arrivée
        # Convention : 1 = rive d'arrivée
        f.write('    <var id="fH1">1</var>\n')
        f.write('    <var id="fW1">1</var>\n')
        f.write('    <var id="fH2">1</var>\n')
        f.write('    <var id="fW2">1</var>\n')
        f.write('    <var id="fB">1</var>\n')

        f.write('    <var id="H1" type="int extensional">0 1</var>\n')
        f.write('    <var id="W1" type="int extensional">0 1</var>\n')
        f.write('    <var id="H2" type="int extensional">0 1</var>\n')
        f.write('    <var id="W2" type="int extensional">0 1</var>\n')
        f.write('    <var id="B" type="int extensional">0 1</var>\n')

        f.write('    <vararray id="state">H1 W1 H2 W2 B</vararray>\n')
        f.write('    <vararray id="initial">iH1 iW1 iH2 iW2 iB</vararray>\n')
        f.write('    <vararray id="final">fH1 fW1 fH2 fW2 fB</vararray>\n')

        f.write('  </variables>\n\n')
        f.write('</instance>\n')


def main():
    print("Step 1: génération des états valides...")
    valid_states = generate_valid_states()

    print(f"Nombre d'états valides : {len(valid_states)} sur 32 états possibles")

    print("Step 2: génération des transitions...")
    transitions = generate_transitions(valid_states)

    print(f"Nombre de transitions : {len(transitions)}")

    print("Step 3: écriture du fichier XML...")
    output_file = "maris_jaloux.xml"
    write_xml(output_file, transitions)

    print(f"Fichier généré : {output_file}")
    print()
    print("Convention utilisée :")
    print("0 = rive de départ")
    print("1 = rive d'arrivée")
    print("État initial = 00000")
    print("État final   = 11111")


if __name__ == "__main__":
    main()