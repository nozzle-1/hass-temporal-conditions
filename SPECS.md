# Temporal Conditions for Home Assistant

## 1. Présentation du projet

Développer une intégration personnalisée pour Home Assistant nommée **Temporal Conditions**, permettant d'ajouter des conditions temporelles directement dans l'éditeur graphique des automatisations et des scripts.

### Identité

- Nom : Temporal Conditions
- Repository : `ha-temporal-conditions`
- Domaine Home Assistant : `temporal_conditions`
- Version initiale : `1.0.0`
- Licence : MIT
- Langage : Python
- Distribution : intégration personnalisée compatible HACS et installation manuelle.
- Langues : anglais et français.

### Description

Additional temporal conditions for Home Assistant automations and scripts, with native graphical configuration.

## 2. Objectifs

L'intégration doit permettre aux utilisateurs de définir des conditions temporelles avancées sans écrire de YAML, de templates Jinja ou de code.

Chaque condition doit être disponible directement dans l'éditeur natif de Home Assistant.

L'intégration ne doit nécessiter :

- Aucun capteur intermédiaire.
- Aucun helper.
- Aucune entité supplémentaire.
- Aucun calendrier.
- Aucun service externe.
- Aucune modification du frontend.
- Aucune modification du Core de Home Assistant.
- Aucune dépendance à Clockwork ou Spook.
- Aucune dépendance Python externe à l'exécution.

Chaque instance d'une condition doit posséder sa propre configuration, indépendante des autres automatisations.

## 3. Catalogue des conditions

| Identifiant | Français | Anglais |
|---|---|---|
| `between_dates` | Entre deux dates | Between dates |
| `before_date` | Avant une date | Before date |
| `after_date` | Après une date | After date |
| `is_month` | Mois de l'année | Month of the year |
| `is_season` | Saison | Season |
| `is_week` | Semaine de l'année | Week of the year |
| `is_day_of_month` | Jour du mois | Day of the month |
| `recurring_period` | Période récurrente | Recurring period |

Toutes les conditions retournent un résultat booléen.

Les identifiants doivent être préfixés par le domaine `temporal_conditions`.

## 4. Spécifications fonctionnelles

### 4.1. Between dates

Identifiant : `temporal_conditions.between_dates`

Détermine si la date actuelle appartient à une plage de dates.

**Paramètres**

| Champ | Type | Obligatoire | Défaut |
|---|---|---|---|
| `start_date` | Date | Oui | Aucun |
| `end_date` | Date | Oui | Aucun |
| `annual` | Booléen | Non | false |

**Comportement**

- Les deux bornes sont inclusives.
- L'heure actuelle n'intervient pas dans la comparaison.
- Si `annual` est désactivé, comparer les dates complètes.
- Si `annual` est activé, comparer uniquement les mois et les jours.
- Autoriser les périodes annuelles à cheval sur deux années.
- Rejeter une date de fin antérieure à la date de début lorsque la répétition annuelle est désactivée.
- Deux dates identiques correspondent à une période d'une seule journée.

**Exemple YAML cible**

```yaml
condition: temporal_conditions.between_dates
options:
  start_date: "2026-12-01"
  end_date: "2027-01-07"
  annual: true
```

**Cas d'utilisation**

Activer les décorations de Noël entre le 1er décembre et le 7 janvier, chaque année.

### 4.2. Before date

Identifiant : `temporal_conditions.before_date`

Détermine si la date actuelle précède une date donnée.

**Paramètres**

| Champ | Type | Obligatoire | Défaut |
|---|---|---|---|
| `date` | Date | Oui | Aucun |
| `annual` | Booléen | Non | false |
| `inclusive` | Booléen | Non | false |

**Comportement**

- Par défaut, la date sélectionnée est exclue.
- Si `inclusive` est activé, la date sélectionnée est incluse.
- En mode annuel, ignorer l'année et comparer les couples mois/jour dans l'année civile.

```yaml
condition: temporal_conditions.before_date
options:
  date: "2027-06-01"
  annual: false
  inclusive: false
```

### 4.3. After date

Identifiant : `temporal_conditions.after_date`

Détermine si la date actuelle suit une date donnée.

**Paramètres**

| Champ | Type | Obligatoire | Défaut |
|---|---|---|---|
| `date` | Date | Oui | Aucun |
| `annual` | Booléen | Non | false |
| `inclusive` | Booléen | Non | false |

**Comportement**

Identique à Before date, avec une comparaison inversée.

```yaml
condition: temporal_conditions.after_date
options:
  date: "2027-09-01"
  annual: true
  inclusive: true
```

### 4.4. Month of the year

Identifiant : `temporal_conditions.is_month`

Détermine si le mois actuel appartient à une liste de mois sélectionnés.

**Paramètres**

- `months` : liste obligatoire d'entiers compris entre 1 et 12.

**Interface**

Sélecteur multiple proposant les douze mois de l'année, avec leurs noms traduits.

```yaml
condition: temporal_conditions.is_month
options:
  months:
    - 6
    - 7
    - 8
```

**Cas d'utilisation**

Autoriser une automatisation uniquement pendant les mois de juin, juillet et août.

### 4.5. Season

Identifiant : `temporal_conditions.is_season`

Détermine si la date actuelle appartient à une ou plusieurs saisons sélectionnées.

**Paramètres**

- `seasons` : liste de saisons.
- `hemisphere` : `auto`, `north` ou `south`, avec `auto` par défaut.

**Valeurs possibles**

- `spring`
- `summer`
- `autumn`
- `winter`

Utiliser les saisons météorologiques.

| Saison | Hémisphère Nord | Hémisphère Sud |
|---|---|---|
| Printemps | Mars à mai | Septembre à novembre |
| Été | Juin à août | Décembre à février |
| Automne | Septembre à novembre | Mars à mai |
| Hiver | Décembre à février | Juin à août |

En mode automatique, déterminer l'hémisphère à partir de la latitude configurée dans Home Assistant.

Pour une latitude exactement égale à zéro, utiliser conventionnellement l'hémisphère Nord et documenter ce choix.

```yaml
condition: temporal_conditions.is_season
options:
  seasons:
    - summer
  hemisphere: auto
```

Ne pas implémenter les saisons astronomiques dans la première version.

### 4.6. Week of the year

Identifiant : `temporal_conditions.is_week`

Détermine si le numéro de semaine actuel appartient à une liste de semaines sélectionnées.

**Paramètres**

- `weeks` : liste obligatoire d'entiers compris entre 1 et 53.

**Comportement**

- Respecter la numérotation ISO 8601.
- La semaine commence le lundi.
- La première semaine est celle contenant le premier jeudi de l'année.
- Gérer correctement les semaines ISO appartenant à une année différente de l'année civile.
- La semaine 53 ne correspond à aucune date lorsqu'elle n'existe pas dans l'année ISO concernée.

Utiliser `date.isocalendar()`.

```yaml
condition: temporal_conditions.is_week
options:
  weeks:
    - 28
    - 29
    - 30
```

### 4.7. Day of the month

Identifiant : `temporal_conditions.is_day_of_month`

Détermine si le jour actuel du mois correspond à une sélection.

**Paramètres**

- `days` : liste d'entiers compris entre 1 et 31.
- `include_last_day` : booléen, désactivé par défaut.

Au moins un jour doit être sélectionné ou l'option du dernier jour doit être activée.

**Comportement**

- Un jour inexistant dans un mois ne correspond jamais.
- Gérer les mois de 28, 29, 30 et 31 jours.
- Lorsque `include_last_day` est activé, accepter également le dernier jour réel du mois.

```yaml
condition: temporal_conditions.is_day_of_month
options:
  days:
    - 1
    - 15
  include_last_day: true
```

**Cas d'utilisation**

Exécuter une automatisation le premier, le quinzième et le dernier jour de chaque mois.

### 4.8. Recurring period

Identifiant : `temporal_conditions.recurring_period`

Détermine si la date actuelle appartient à une période active se répétant selon un cycle régulier exprimé en jours calendaires.

**Paramètres**

| Champ | Type | Obligatoire |
|---|---|---|
| `anchor_date` | Date de référence | Oui |
| `cycle_days` | Entier positif | Oui |
| `active_days` | Entier positif | Oui |

**Comportement**

- La date de référence représente le premier jour du premier cycle.
- Avant la date de référence, la condition retourne false.
- La période active commence au premier jour de chaque cycle.
- La durée active doit être inférieure ou égale à la durée du cycle.

**Algorithme**

```python
elapsed_days = (today - anchor_date).days

if elapsed_days < 0:
    return False

return elapsed_days % cycle_days < active_days
```

**Exemple**

```yaml
condition: temporal_conditions.recurring_period
options:
  anchor_date: "2027-01-01"
  cycle_days: 14
  active_days: 7
```

Cet exemple représente une semaine active suivie d'une semaine inactive, répétée indéfiniment.

**Cas d'utilisation**

- Garde alternée.
- Alternance de semaines de travail.
- Plannings cycliques.
- Arrosage périodique.
- Occupation alternée d'une résidence.

## 5. Règles transversales

### 5.1. Fuseau horaire

Toutes les évaluations doivent utiliser la date locale de Home Assistant.

Utiliser les utilitaires temporels officiels de Home Assistant, notamment `homeassistant.util.dt`, plutôt que `datetime.now()` sans fuseau horaire.

La date du système hôte ne doit pas constituer une référence indépendante.

### 5.2. Années bissextiles

Le 29 février est une date valide lorsqu'elle est configurée à partir d'une année bissextile.

Pour les comparaisons annuelles, utiliser les couples mois/jour plutôt que reconstruire une date dans l'année actuelle.

Une période annuelle limitée au 29 février ne correspond à aucune journée pendant une année non bissextile.

Ne jamais substituer automatiquement le 28 février ou le 1er mars.

### 5.3. Inversion des conditions

Ne pas ajouter de paramètre d'inversion spécifique à chaque condition.

Utiliser la condition logique NOT native de Home Assistant.

Les conditions doivent être composables avec les opérateurs AND, OR et NOT.

### 5.4. Validation

Toute configuration invalide doit être rejetée lors de sa validation, en utilisant les mécanismes officiels de Home Assistant.

Vérifier notamment :

- Les champs obligatoires.
- Les dates invalides.
- Les plages de dates incohérentes.
- Les listes de sélection vides.
- Les valeurs hors limites.
- Les saisons inconnues.
- Les durées de cycles invalides.

Une erreur de configuration ne doit jamais provoquer une validation positive de la condition.

### 5.5. Évaluation

Les conditions doivent être évaluées au moment où Home Assistant les sollicite.

Elles ne doivent pas :

- Déclencher automatiquement une automatisation.
- Créer de tâches périodiques.
- Utiliser du polling.
- Programmer des événements à minuit.
- Maintenir un état persistant.
- Effectuer des appels réseau.

Les conditions doivent être sans effet de bord.

## 6. Interface utilisateur

Utiliser exclusivement les sélecteurs natifs de Home Assistant.

| Donnée | Sélecteur |
|---|---|
| Date | Date selector |
| Booléen | Boolean selector |
| Liste de mois | Select selector, multiple |
| Liste de saisons | Select selector, multiple |
| Liste de semaines | Select selector, multiple |
| Liste de jours | Select selector, multiple |
| Nombre de jours | Number selector |
| Hémisphère | Select selector |

Les conditions doivent disposer :

- D'un nom explicite.
- D'une description.
- D'une icône Material Design.
- De champs traduits.
- De descriptions de champs traduites.
- De valeurs par défaut appropriées.

Les sélecteurs doivent permettre une configuration complète depuis l'éditeur graphique.

Aucune saisie manuelle de YAML ne doit être nécessaire.

## 7. Architecture technique

Utiliser l'API officielle des conditions d'intégration de Home Assistant.

Avant de commencer l'implémentation, examiner la documentation et le code source de la version cible afin de confirmer les signatures, les classes de base, les schémas de validation et le format des métadonnées.

Les exemples YAML de cette spécification représentent le contrat fonctionnel souhaité. Les adapter si le format officiel de Home Assistant l'exige.

### Structure cible

```text
ha-temporal-conditions/
├── custom_components/
│   └── temporal_conditions/
│       ├── __init__.py
│       ├── manifest.json
│       ├── config_flow.py
│       ├── const.py
│       ├── condition.py
│       ├── conditions.yaml
│       ├── temporal.py
│       ├── icons.json
│       ├── strings.json
│       └── translations/
│           ├── en.json
│           └── fr.json
├── tests/
│   ├── conftest.py
│   ├── test_config_flow.py
│   ├── test_between_dates.py
│   ├── test_before_date.py
│   ├── test_after_date.py
│   ├── test_month.py
│   ├── test_season.py
│   ├── test_week.py
│   ├── test_day_of_month.py
│   ├── test_recurring_period.py
│   └── test_conditions.py
├── .github/
│   └── workflows/
│       ├── ci.yaml
│       ├── hassfest.yaml
│       └── hacs.yaml
├── hacs.json
├── pyproject.toml
├── README.md
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

Adapter cette structure aux exigences réelles de Home Assistant.

### Séparation des responsabilités

**condition.py**

Adaptateur entre l'API Home Assistant et la logique métier.

Responsabilités :

- Enregistrement des conditions.
- Validation des paramètres.
- Récupération de la date locale.
- Appel des fonctions métier.
- Retour du résultat à Home Assistant.

**temporal.py**

Logique métier indépendante de Home Assistant.

Les fonctions doivent être pures, typées et testables indépendamment.

La date actuelle doit être transmise explicitement aux fonctions.

Fonctions attendues :

- `is_between_dates()`
- `is_before_date()`
- `is_after_date()`
- `is_month()`
- `is_season()`
- `is_week()`
- `is_day_of_month()`
- `is_recurring_period()`

Éviter la duplication de logique entre les conditions.

**conditions.yaml**

Déclaration des conditions, des champs et des sélecteurs graphiques.

**config_flow.py**

Permettre l'ajout de l'intégration depuis les paramètres de Home Assistant.

Une seule instance de l'intégration doit être autorisée.

Aucune configuration globale supplémentaire ne doit être demandée à l'utilisateur.

## 8. Qualité du code

- Typage Python complet.
- Respect des conventions de développement Home Assistant.
- Fonctions courtes et à responsabilité unique.
- Docstrings en anglais.
- Constantes centralisées.
- Utilisation de Ruff pour le linting et le formatage.
- Utilisation de pytest pour les tests.
- Utilisation de pytest-homeassistant-custom-component pour les tests d'intégration, dans une version compatible.
- Aucune dépendance externe à l'exécution.
- Aucun monkey patch.
- Aucun accès non documenté au frontend.
- Aucun code mort.
- Aucun TODO bloquant.

Ne pas introduire d'abstraction générique inutile.

## 9. Stratégie de tests

Les tests doivent être déterministes et indépendants de la date réelle d'exécution.

### Cas fonctionnels obligatoires

| Condition | Cas testé | Résultat |
|---|---|---|
| Between dates | Date sur la borne de début | true |
| Between dates | Date sur la borne de fin | true |
| Between dates | Date hors période | false |
| Between dates | 15 décembre à 7 janvier, le 2 janvier | true |
| Between dates | Même période, le 1er février | false |
| Between dates | Deux dates identiques | Journée unique |
| Between dates | Bornes inversées sans répétition | Erreur |
| Before date | Date identique, non inclusive | false |
| Before date | Date identique, inclusive | true |
| After date | Date identique, non inclusive | false |
| After date | Date identique, inclusive | true |
| Month | Mois sélectionné | true |
| Month | Mois non sélectionné | false |
| Season | Juillet, hémisphère Nord, été | true |
| Season | Juillet, hémisphère Sud, été | false |
| Week | 1er janvier 2021, semaine 53 | true |
| Week | Semaine non sélectionnée | false |
| Day of month | 31 dans un mois de 30 jours | false |
| Day of month | Dernier jour de février non bissextile | 28 |
| Day of month | Dernier jour de février bissextile | 29 |
| Recurring period | Avant la date de référence | false |
| Recurring period | Premier jour actif | true |
| Recurring period | Premier jour inactif | false |
| Recurring period | Début du cycle suivant | true |
| Recurring period | Durée active supérieure au cycle | Erreur |

Ajouter des tests couvrant :

- Les années bissextiles.
- Le passage d'une année à l'autre.
- Les changements d'heure.
- Les différences entre date UTC et date locale.
- Les paramètres manquants ou invalides.
- L'enregistrement de toutes les conditions.
- Le chargement de l'intégration.
- La prévention des installations multiples.
- Les combinaisons AND, OR et NOT.
- L'utilisation de plusieurs instances indépendantes d'une condition.
- La cohérence entre les schémas Python et les métadonnées graphiques.

Objectif de couverture : au moins 95 % de la logique métier.

## 10. Distribution et compatibilité

Préparer l'intégration pour une installation manuelle et une distribution compatible avec HACS.

Déterminer la version minimale de Home Assistant supportant effectivement l'API utilisée par l'intégration.

Ne pas inventer cette version minimale : la vérifier dans le code source, puis la confirmer par des tests.

Documenter les versions compatibles dans le README et les métadonnées de distribution.

Vérifier également le mécanisme de distribution communautaire officiellement applicable à la version cible de Home Assistant.

Mettre en place les workflows GitHub Actions pour :

- Les tests unitaires.
- Les tests d'intégration.
- Le linting.
- La validation Hassfest.
- La validation HACS, lorsque applicable.

Utiliser le versionnage sémantique.

Ne pas inventer le propriétaire du dépôt, son URL ou les informations de mainteneur. Utiliser les métadonnées du dépôt existant ou signaler les informations manquantes.

## 11. Documentation

Le README doit contenir :

- Une présentation de l'intégration.
- Le catalogue des conditions.
- Les instructions d'installation.
- Les instructions de configuration.
- Les versions compatibles de Home Assistant.
- Des exemples YAML pour chaque condition.
- Des exemples de cas d'utilisation.
- Les conventions temporelles utilisées.
- Les limitations connues.
- Les instructions de contribution.
- Les instructions d'exécution des tests.

Rédiger la documentation principale en anglais.

Prévoir des instructions permettant de réaliser des captures réelles de l'éditeur graphique.

Ne pas présenter des maquettes comme des captures fonctionnelles.

## 12. Hors périmètre de la version 1.0

- Déclencheurs temporels personnalisés.
- Capteurs et autres entités.
- Jours fériés.
- Vacances scolaires.
- Calendriers externes.
- Saisons astronomiques.
- Calculs liés à la position du soleil.
- Comparaison de durées depuis le changement d'état d'une entité.
- Interface frontend personnalisée.
- Services Home Assistant supplémentaires.
- Télémétrie.
- Stockage de données.

## 13. Critères d'acceptation

La version 1.0 est considérée comme terminée lorsque :

- [ ] L'intégration peut être installée.
- [ ] L'intégration peut être ajoutée depuis les paramètres.
- [ ] Les huit conditions sont disponibles dans l'éditeur graphique.
- [ ] Chaque condition peut être entièrement configurée sans YAML.
- [ ] Les conditions fonctionnent dans les automatisations et les scripts.
- [ ] Les conditions fonctionnent avec AND, OR et NOT.
- [ ] Les dates locales sont utilisées correctement.
- [ ] Les périodes annuelles interannuelles sont correctement évaluées.
- [ ] Les années bissextiles sont correctement gérées.
- [ ] Les traductions françaises et anglaises sont complètes.
- [ ] Toutes les configurations invalides sont rejetées.
- [ ] Aucune entité supplémentaire n'est créée.
- [ ] Aucun polling n'est effectué.
- [ ] Tous les tests passent.
- [ ] Le linting passe.
- [ ] La couverture métier atteint 95 %.
- [ ] Les validations de distribution applicables passent.
- [ ] La documentation est complète.
- [ ] La compatibilité avec une instance réelle de Home Assistant est vérifiée.

## 14. Instructions d'exécution pour Codex

1. Examiner le dépôt existant.
2. Vérifier la documentation officielle de Home Assistant.
3. Étudier l'implémentation des conditions natives.
4. Étudier Spook et Clockwork comme références techniques.
5. Identifier et documenter la version minimale compatible.
6. Initialiser la structure du projet.
7. Implémenter les fonctions métier.
8. Écrire les tests unitaires.
9. Implémenter l'intégration avec Home Assistant.
10. Déclarer les conditions et leurs sélecteurs.
11. Ajouter les traductions et les icônes.
12. Écrire les tests d'intégration.
13. Configurer les workflows CI.
14. Rédiger la documentation.
15. Exécuter tous les tests et toutes les validations disponibles.
16. Corriger les erreurs détectées.
17. Produire un rapport final d'implémentation.

Ne pas se limiter à générer un squelette de projet.

Fournir une intégration complète, fonctionnelle et maintenable.

Lorsque les signatures de l'API diffèrent des hypothèses de cette spécification, privilégier l'API officielle tout en conservant le contrat fonctionnel.

Ne jamais déclarer une validation réussie si elle n'a pas réellement été exécutée.

## 15. Références techniques

- Home Assistant Developer Documentation — Triggers and conditions :
https://contributors.home-assistant.io/core/integrations/triggers-and-conditions/

- Home Assistant Core :
https://github.com/home-assistant/core

- Home Assistant Frontend :
https://github.com/home-assistant/frontend

- Home Assistant Selectors :
https://www.home-assistant.io/docs/blueprint/selectors/

- Home Assistant Conditions :
https://www.home-assistant.io/docs/scripts/conditions/

- Spook :
https://github.com/frenck/spook

- Clockwork :
https://github.com/mutilator/Clockwork

- HACS Integration Publishing :
https://hacs.dev/docs/publish/integration/
