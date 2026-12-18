# Louer un studio à Paris pour cinq mois avec un budget précis

Le loyer le plus bas peut demander moins de trésorerie le premier jour et coûter plus cher à la fin du séjour. Deux questions permettent de le voir. Combien faut-il avancer à l’arrivée ? Quelle somme restera dépensée après cinq mois si le dépôt est rendu en totalité ?

## Que disent les annonces à Paris ?

Le 17 décembre 2026, le [relevé de CatCasa](../docs/data/asking-rents.csv) comprenait **quatre studios** proposés sur Spacest à Paris, de 1 200 à 2 000 € par mois. L’échantillon est trop petit pour publier une médiane selon la [méthode de l’étude](https://jason-shen2.github.io/catcasa-rental-data/methods.html). Les montants ci-dessous sont deux exemples inventés pour comparer des devis. Ils ne décrivent aucune de ces quatre annonces.

## Quel studio respecte deux plafonds à la fois ?

Les deux devis supposent que le premier mois, les frais et le dépôt sont demandés à l’entrée. Le forfait de charges de B est compris dans la mensualité indiquée. Les frais de réservation ou de dossier sont comptés une seule fois.

| Poste | A | B |
|---|---:|---:|
| Mensualité annoncée | 1 250 € | 1 390 € |
| Charges en plus chaque mois | 120 € | 0 € |
| Frais uniques | 180 € | 0 € |
| Dépôt avancé | 1 250 € | 2 000 € |
| Somme à avancer à l’entrée | **2 800 €** | **3 390 €** |
| Coût sur cinq mois si le dépôt est intégralement rendu | **7 030 €** | **6 950 €** |

B économise 80 € sur la durée, mais demande 590 € de plus à l’entrée. Avec 3 000 € disponibles le premier jour et une limite de 7 000 € sur cinq mois, **aucun des deux devis ne respecte les deux contraintes**. A dépasse le budget total de 30 € et B dépasse la trésorerie initiale de 390 €.

Ce calcul suppose cinq mois complets, aucun autre frais et aucune retenue sur le dépôt. Pour un devis réel, demander par écrit ce qui reste à payer en plus des charges annoncées, les dates des versements et les conditions de restitution.

## Comment formuler une recherche pour la rentrée ?

> Pour une personne à Paris à partir du 1er février 2027, cherche avec CatCasa un studio meublé pour cinq mois. Le budget de logement est de 7 000 € pour tout le séjour, hors dépôt récupérable. À l’entrée, le total à avancer ne peut pas dépasser 3 000 €, dépôt compris. Pour chaque studio, indique la durée minimale, la date d’entrée, les charges et frais inconnus et le lien vers l’annonce. Si un montant manque, précise ce qu’il faut demander au gestionnaire avant de classer le studio.

Pour le plafond de 7 000 €, 1 400 € par mois est la borne la plus haute avant frais. Si 180 € sont facturés une fois, la borne mensuelle charges comprises tombe à 1 364 €. Les filtres de loyer ne suffisent donc pas à eux seuls.

## Où trouver les offres et les conditions de connexion ?

La [recherche en ligne à Paris](https://catcasa.io/fr/paris) ouvre les annonces. Pour passer par un assistant compatible, suivre le [guide de CatCasa en français](https://catcasa.io/ai?lang=fr) et renseigner cette adresse de serveur MCP.

```text
https://catcasa.io/api/agent/v1/mcp
```

Le [registre officiel](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0) décrit `io.catcasa/rentals` en version 1.1.0. La connexion utilise Streamable HTTP et OAuth. La recherche est en lecture seule. Les dates et le montant final restent à confirmer auprès du fournisseur.

CatCasa · [Détails techniques](README.md) · [Données et méthode](../README.md)
