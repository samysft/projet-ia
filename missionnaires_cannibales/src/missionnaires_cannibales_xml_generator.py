#!/usr/bin/env python3
from collections import deque

TOTAL_M = 5
TOTAL_C = 5
BOAT_CAPACITY = 3

INITIAL_STATE = (0, 0, 0)  # M arrivés, C arrivés, bateau
FINAL_STATE = (5, 5, 1)


def is_bank_safe(m, c):
    """
    Une rive est sûre si :
    - il n'y a pas de missionnaires ;
    - ou les missionnaires sont au moins aussi nombreux que les cannibales.
    """
    return m == 0 or m >= c


def is_valid_state(m, c, b):
    """
    Vérifie si un état est valide.
    m, c = nombres arrivés sur la rive d'arrivée.
    """
    if not (0 <= m <= TOTAL_M and 0 <= c <= TOTAL_C):
        return False

    # Rive d'arrivée
    arrival_m = m
    arrival_c = c

    # Rive de départ
    start_m = TOTAL_M - m
    start_c = TOTAL_C - c

    return is_bank_safe(arrival_m, arrival_c) and is_bank_safe(start_m, start_c)


def is_boat_safe(dm, dc):
    """
    Vérifie si le contenu du bateau est valide.
    dm = missionnaires dans le bateau
    dc = cannibales dans le bateau

    Le bateau transporte entre 1 et 3 personnes.
    Si des missionnaires sont dans le bateau, ils ne doivent pas être moins nombreux que les cannibales.
    """
    total = dm + dc

    if total < 1 or total > BOAT_CAPACITY:
        return False

    if dm > 0 and dc > dm:
        return False

    return True


def possible_boat_loads():
    """
    Génère tous les chargements possibles du bateau.
    """
    loads = []

    for dm in range(0, BOAT_CAPACITY + 1):
        for dc in range(0, BOAT_CAPACITY + 1):
            if is_boat_safe(dm, dc):
                loads.append((dm, dc))

    return loads


def next_states(state):
    """
    Génère les états accessibles depuis un état donné.
    """
    m, c, b = state
    results = []

    for dm, dc in possible_boat_loads():

        if b == 0:
            # Le bateau part de la rive de départ vers la rive d'arrivée.
            available_m = TOTAL_M - m
            available_c = TOTAL_C - c

            if dm <= available_m and dc <= available_c:
                new_state = (m + dm, c + dc, 1)

                if is_valid_state(*new_state):
                    results.append(new_state)

        else:
            # Le bateau revient de la rive d'arrivée vers la rive de départ.
            available_m = m
            available_c = c

            if dm <= available_m and dc <= available_c:
                new_state = (m - dm, c - dc, 0)

                if is_valid_state(*new_state):
                    results.append(new_state)

    return sorted(set(results))


def generate_reachable_graph():
    """
    Explore le graphe depuis l'état initial.
    Ne conserve que les états atteignables.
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


def state_to_str(state):
    return f"{state[0]}{state[1]}{state[2]}"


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

        # État initial : personne n'a traversé, bateau au départ
        f.write('    <var id="iM">0</var>\n')
        f.write('    <var id="iC">0</var>\n')
        f.write('    <var id="iB">0</var>\n')

        # État final : tout le monde a traversé, bateau à l'arrivée
        f.write('    <var id="fM">5</var>\n')
        f.write('    <var id="fC">5</var>\n')
        f.write('    <var id="fB">1</var>\n')

        f.write('    <var id="M" type="int extensional">0 1 2 3 4 5</var>\n')
        f.write('    <var id="C" type="int extensional">0 1 2 3 4 5</var>\n')
        f.write('    <var id="B" type="int extensional">0 1</var>\n')

        f.write('    <vararray id="state">M C B</vararray>\n')
        f.write('    <vararray id="initial">iM iC iB</vararray>\n')
        f.write('    <vararray id="final">fM fC fB</vararray>\n')

        f.write('  </variables>\n\n')
        f.write('</instance>\n')


def main():
    print("Step 1: génération du graphe atteignable...")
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
    output_file = "missionnaires_cannibales.xml"
    write_xml(output_file, transitions)

    print(f"Fichier généré : {output_file}")
    print()
    print("État initial = 000")
    print("État final   = 551")
    print("Solution proposée :")
    print("000 -> 021 -> 010 -> 041 -> 030 -> 331 -> 220 -> 521 -> 510 -> 531 -> 520 -> 551")


if __name__ == "__main__":
    main()