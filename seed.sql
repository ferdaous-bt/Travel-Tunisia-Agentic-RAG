-- Jeu pédagogique fictif. Prix en dinars par nuit ou par activité.
PRAGMA foreign_keys=ON;
BEGIN;
INSERT INTO destinations VALUES (1,'Tozeur','Sud'),(2,'Kairouan','Centre'),(3,'Dougga','Nord-Ouest'),(4,'Tunis','Nord');
INSERT INTO hotels VALUES (1,'Oasis Azur',120,3,1),(2,'Dunes Ambre',190,4,1),(3,'Dar Palmeraie',95,2,1),
(4,'Dar Bassins',130,3,2),(5,'Maison Safran',170,4,2),(6,'Les Colonnes',110,3,3),(7,'Dar Théâtre',155,4,3),
(8,'Jasmin du Lac',145,3,4),(9,'Patio Carthage',230,5,4);
INSERT INTO activites VALUES (1,'Balade dans la palmeraie',35,1),(2,'Sortie en 4x4',85,1),
(3,'Atelier de tapis',60,2),(4,'Visite de la médina',25,2),(5,'Circuit archéologique',40,3),
(6,'Randonnée',30,3),(7,'Circuit des souks',20,4),(8,'Atelier de cuisine',75,4);
COMMIT;
