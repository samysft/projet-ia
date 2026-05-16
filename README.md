# Projet IA — Résolution de problèmes par graphes d'états

Projet réalisé dans le cadre du cours **Concepts d'IA**.

Ce projet consiste à modéliser plusieurs problèmes sous forme de **graphes d'états**.  
Un état est représenté par un nœud, une transition valide par un arc, et une solution correspond à un chemin entre l'état initial et l'état final.

Le projet contient aussi des scripts permettant de générer des fichiers XML, de convertir XML ↔ DOT, et d'afficher une solution directement dans un graphe.

---

## Problèmes traités

### 1. Loup-Chèvre-Salade

Dossier :

```text
loup_chevre_salade/
```

Variables :

```text
F L C S
```

- `F` : fermier / bateau
- `L` : loup
- `C` : chèvre
- `S` : salade

Convention :

```text
0 = rive de départ
1 = rive d'arrivée
```

État initial :

```text
0000
```

État final :

```text
1111
```

---

### 2. Seaux de Die Hard

Dossier :

```text
dieHard/
```

Variables :

```text
S3 S5
```

- `S3` : quantité d'eau dans le seau de 3 litres
- `S5` : quantité d'eau dans le seau de 5 litres

État initial :

```text
00
```

État final choisi :

```text
34
```

L'objectif réel est d'obtenir 4 litres dans le seau de 5 litres.  
L'état `34` vérifie cette condition car `S5 = 4`.

---

### 3. Missionnaires et Cannibales

Dossier :

```text
missionnaires_cannibales/
```

Variables :

```text
M C B
```

- `M` : nombre de missionnaires arrivés sur la rive d'arrivée
- `C` : nombre de cannibales arrivés sur la rive d'arrivée
- `B` : position du bateau

État initial :

```text
000
```

État final :

```text
551
```

---

### 4. Maris jaloux

Dossier :

```text
maris_jaloux/
```

Ce problème est utilisé comme exemple supplémentaire pour tester les scripts génériques du projet.

---

## Structure du projet

```text
projet-ia/
├── Prompts/
│   ├── prompt_generique.txt
│   ├── prompt_loup_chevre_salade.txt
│   ├── prompt_dieHard.txt
│   ├── prompt_missionnaires_cannibales.txt
│   └── prompt_maris_jaloux.txt
│
├── src/
│   ├── xml_to_dot.py
│   ├── dot_to_xml.py
│   ├── highlight_solution.py
│   └── llm_output_to_xml_dot.py
│
├── loup_chevre_salade/
│   ├── src/
│   ├── xml/
│   ├── dot/
│   ├── graphs/
│   └── solutions.txt
│
├── dieHard/
│   ├── src/
│   ├── xml/
│   ├── dot/
│   └── graphs/
│
├── missionnaires_cannibales/
│   ├── src/
│   ├── xml/
│   ├── dot/
│   └── graphs/
│
├── maris_jaloux/
│   ├── src/
│   ├── xml/
│   ├── dot/
│   ├── graphs/
│   └── solutions/
│
└── llm_outputs/
    ├── loup_chevre_salade/
    ├── dieHard/
    └── missionnaires_cannibales/
```

---

## Prérequis

Le projet utilise :

- Python 3
- Graphviz
- Java seulement pour utiliser le solveur fourni par l'enseignant

Installation de Graphviz sous Linux :

```bash
sudo apt update
sudo apt install graphviz
```

Vérification :

```bash
dot -V
```

---

## Scripts principaux

### Convertir XML vers DOT

Script :

```text
src/xml_to_dot.py
```

Commande générale :

```bash
python3 src/xml_to_dot.py input.xml output.dot
```

Exemple :

```bash
python3 src/xml_to_dot.py \
  loup_chevre_salade/xml/loup_chevre_salade.xml \
  loup_chevre_salade/dot/loup_chevre_salade.dot
```

---

### Convertir DOT vers XML

Script :

```text
src/dot_to_xml.py
```

Commande générale :

```bash
python3 src/dot_to_xml.py input.dot output.xml INITIAL FINAL
```

Exemple :

```bash
python3 src/dot_to_xml.py \
  loup_chevre_salade/dot/loup_chevre_salade.dot \
  loup_chevre_salade/xml/loup_chevre_salade_from_dot.xml \
  0000 \
  1111
```

---

### Générer une image depuis un DOT

Commande générale :

```bash
dot -Tpng input.dot -o output.png
```

Exemple :

```bash
dot -Tpng \
  loup_chevre_salade/dot/loup_chevre_salade.dot \
  -o loup_chevre_salade/graphs/loup_chevre_salade.png
```

---

### Afficher une solution dans un graphe

Script :

```text
src/highlight_solution.py
```

Ce script prend un graphe DOT complet et génère un nouveau graphe où :

- les arcs hors solution restent noirs ;
- les arcs de la solution sont rouges ;
- le graphe complet reste visible.

Commande générale :

```bash
python3 src/highlight_solution.py input.dot output_solution.dot "etat1 -> etat2 -> etat3"
```

Exemple :

```bash
python3 src/highlight_solution.py \
  loup_chevre_salade/dot/loup_chevre_salade.dot \
  loup_chevre_salade/dot/loup_chevre_salade_solution_1.dot \
  "0000 -> 1010 -> 0010 -> 1110 -> 0100 -> 1101 -> 0101 -> 1111"
```

Puis générer l'image :

```bash
dot -Tpng \
  loup_chevre_salade/dot/loup_chevre_salade_solution_1.dot \
  -o loup_chevre_salade/graphs/loup_chevre_salade_solution_1.png
```

---

## Partie LLM

Le dossier `Prompts/` contient les prompts utilisés pour demander à un LLM de générer une table de transitions.

Le LLM doit produire une sortie structurée sous cette forme :

```text
VARIABLES:
...

DOMAINS:
...

INITIAL:
...

FINAL:
...

TRANSITIONS:
...

OPTIMAL_SOLUTION:
...
```

La réponse du LLM est sauvegardée dans le dossier `llm_outputs/`.

Le script :

```text
src/llm_output_to_xml_dot.py
```

lit cette réponse et génère automatiquement :

- un fichier XML ;
- un fichier DOT ;
- une image PNG ;
- un graphe contenant directement la solution optimale en rouge.

Commande générale :

```bash
python3 src/llm_output_to_xml_dot.py input_llm.txt output.xml output.dot output.png
```

Exemple avec Loup-Chèvre-Salade :

```bash
python3 src/llm_output_to_xml_dot.py \
  llm_outputs/loup_chevre_salade/loup_chevre_salade_llm_output.txt \
  llm_outputs/loup_chevre_salade/loup_chevre_salade_from_llm.xml \
  llm_outputs/loup_chevre_salade/loup_chevre_salade_from_llm.dot \
  llm_outputs/loup_chevre_salade/loup_chevre_salade_from_llm.png
```

Exemple avec Die Hard :

```bash
python3 src/llm_output_to_xml_dot.py \
  llm_outputs/dieHard/dieHard_llm_output.txt \
  llm_outputs/dieHard/dieHard_from_llm.xml \
  llm_outputs/dieHard/dieHard_from_llm.dot \
  llm_outputs/dieHard/dieHard_from_llm.png
```

Exemple avec Missionnaires-Cannibales :

```bash
python3 src/llm_output_to_xml_dot.py \
  llm_outputs/missionnaires_cannibales/missionnaires_cannibales_llm_output.txt \
  llm_outputs/missionnaires_cannibales/missionnaires_cannibales_from_llm.xml \
  llm_outputs/missionnaires_cannibales/missionnaires_cannibales_from_llm.dot \
  llm_outputs/missionnaires_cannibales/missionnaires_cannibales_from_llm.png
```

---

## Utilisation du solveur fourni par l'enseignant

Le fichier `.jar` fourni par l'enseignant n'est pas inclus dans ce dépôt, conformément aux consignes du projet.

S'il est disponible localement, il peut être placé temporairement dans un dossier `tools/`.

Exemple :

```bash
java -jar tools/TalosExample.jar loup_chevre_salade/xml/loup_chevre_salade.xml
```

Le dossier `tools/` et les fichiers `.jar` ne doivent pas être inclus dans le rendu final.

---

## Fichiers importants

Scripts communs :

```text
src/xml_to_dot.py
src/dot_to_xml.py
src/highlight_solution.py
src/llm_output_to_xml_dot.py
```

Prompts :

```text
Prompts/prompt_generique.txt
Prompts/prompt_loup_chevre_salade.txt
Prompts/prompt_dieHard.txt
Prompts/prompt_missionnaires_cannibales.txt
```

Fichiers XML :

```text
loup_chevre_salade/xml/
dieHard/xml/
missionnaires_cannibales/xml/
```

Graphes DOT :

```text
loup_chevre_salade/dot/
dieHard/dot/
missionnaires_cannibales/dot/
```

Images générées :

```text
loup_chevre_salade/graphs/
dieHard/graphs/
missionnaires_cannibales/graphs/
```

Sorties LLM :

```text
llm_outputs/
```

---

## Fichiers non inclus

Les fichiers suivants ne doivent pas être fournis :

```text
*.jar
*.class
*.exe
__pycache__/
tools/
```

Ils sont exclus afin de respecter les consignes du projet.

---

## Résumé rapide des commandes

Convertir XML vers DOT :

```bash
python3 src/xml_to_dot.py input.xml output.dot
```

Convertir DOT vers XML :

```bash
python3 src/dot_to_xml.py input.dot output.xml INITIAL FINAL
```

Colorer une solution dans un graphe :

```bash
python3 src/highlight_solution.py input.dot output_solution.dot "etat1 -> etat2 -> etat3"
```

Générer une image :

```bash
dot -Tpng input.dot -o output.png
```

Générer XML, DOT et PNG depuis une sortie LLM :

```bash
python3 src/llm_output_to_xml_dot.py input_llm.txt output.xml output.dot output.png
```

---

## Auteur

Projet réalisé par **Samy Saffarbatti**.