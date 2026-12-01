# Guide formateur — corrigés et plan de diffusion

Exemple de formation — toutes les données sont fictives.

Des données aux décisions fiables

Distribuez seulement le paquet de cours pendant l’enseignement, puis le sujet autonome et enfin le sujet différé après le délai réel. Gardez ce corrigé côté formateur. Remplacez une famille déjà exposée par une famille réellement nouvelle et vérifiée. Une semaine est un choix illustratif ; notez le temps écoulé réel. Acceptez les raisonnements valides et les réponses orales ou tabulaires. Notez chaque critère PASS, FAIL ou UNOBSERVED à partir de la réponse réelle.

- G : identifie la granularité et les clés des deux tables (y compris la date pour les relevés cumulatifs), et repère les enregistrements sans correspondance ou dupliqués le cas échéant.
- J : préserve le total prévu et calcule chaque valeur couverte avec l’opération appropriée ; explique la duplication.
- U : distingue zéro et inconnu, fournit le sous-total couvert, qualifie le total complet et propose une vérification.

- Si le total prévu est calculé après la jointure brute, isolez la ligne de base répétée et demandez à quelle table appartient la mesure.
- Si les relevés cumulatifs sont additionnés, opposez un enregistrement additionnel à un total à date ultérieure ; demandez ce qui serait compté deux fois.
- Si une valeur manquante est prise pour zéro, comparez un journal vide complet à un journal vide incomplet.
- Si les trois critères sont satisfaits, proposez une famille nouvelle. Ne déduisez pas une maîtrise durable d’une seule tentative.

## F1 / r1

C1 et C2 sont les clés de la table de base ; les dépenses sont individuelles. Total prévu 20 ; après dédoublonnage, jointure gauche brute : 32. C1 : 5, C2 : inconnu. Sous-total connu 5 ; total complet inconnu. Vérifier la couverture de C2. La copie E1 n’est pas une seconde dépense. Avant dédoublonnage, la jointure gauche brute donnerait 44 ; après, 32.

## F2 / r1

Clé de base : intervention ; clé des relevés : identifiant de relevé, relation plusieurs-à-un. Total prévu 10 heures ; jointure brute : 15. J1 : 3, J2 : 3, J3 : inconnu. Sous-total couvert 6 heures ; total complet inconnu. Vérifier le journal J3. Aucun zéro confirmé. L4 concerne J9, absent de la table de base. Conservez ses 4 heures comme exception ; ne les ajoutez pas au sous-total apparié.

## F3 / r1

Clé de base : lot ; clé du relevé : lot et date. Total prévu 14 livres ; jointure brute : 21. À t2, B1 : 5 (et non 7), B2 : zéro vérifié, B3 : inconnu. Sous-total couvert 5 ; total complet inconnu. Vérifier B3 à t2.
