DROP TABLE IF EXISTS fact_flotteur CASCADE;
DROP TABLE IF EXISTS fact_humain CASCADE;

DROP TABLE IF EXISTS dim_flotteur CASCADE;
DROP TABLE IF EXISTS dim_humain CASCADE;
DROP TABLE IF EXISTS fact_operation CASCADE;
DROP TABLE IF EXISTS dim_contexte CASCADE;
DROP TABLE IF EXISTS dim_evenement CASCADE;
DROP TABLE IF EXISTS dim_meteo CASCADE;
DROP TABLE IF EXISTS dim_lieu CASCADE;
DROP TABLE IF EXISTS dim_temps CASCADE;


CREATE TABLE dim_temps (
    temps_id SERIAL PRIMARY KEY,
    date_jour DATE,
    jour INT,
    mois INT,
    annee INT,
    semaine INT,
    jour_semaine TEXT,
    mois_texte TEXT,
    est_weekend BOOLEAN,
    est_jour_ferie BOOLEAN,
    est_vacances_scolaires BOOLEAN,
    phase_journee TEXT
);

CREATE TABLE dim_lieu (
    lieu_id SERIAL PRIMARY KEY,
    departement TEXT,
    prefecture_maritime TEXT,
    zone_responsabilite TEXT,
    latitude FLOAT,
    longitude FLOAT,
    est_metropolitain BOOLEAN
);

CREATE TABLE dim_meteo (
    meteo_id SERIAL PRIMARY KEY,
    vent_force INT,
    vent_direction INT,
    vent_direction_categorie TEXT,
    mer_force INT,
    maree_port TEXT,
    maree_categorie TEXT,
    maree_coefficient INT
);

CREATE TABLE dim_evenement (
    evenement_id SERIAL PRIMARY KEY,
    type_operation TEXT,
    evenement TEXT,
    categorie_evenement TEXT,
    pourquoi_alerte TEXT,
    qui_alerte TEXT,
    categorie_qui_alerte TEXT,
    moyen_alerte TEXT
);

CREATE TABLE dim_contexte (
    contexte_id SERIAL PRIMARY KEY,
    cross_nom TEXT,
    autorite TEXT,
    seconde_autorite TEXT,
    cross_sitrep TEXT,
    systeme_source TEXT,
    fuseau_horaire TEXT,
    est_dans_dst BOOLEAN,
    est_dans_stm BOOLEAN,
    avec_clandestins BOOLEAN,
    concerne_plongee BOOLEAN,
    implique_wingfoil BOOLEAN,
    sans_flotteur_implique BOOLEAN
);

CREATE TABLE fact_operation (
    operation_id INT PRIMARY KEY,

    temps_id INT NOT NULL,
    lieu_id INT NOT NULL,
    meteo_id INT NOT NULL,
    evenement_id INT NOT NULL,
    contexte_id INT NOT NULL,

    personnes_impliquees INT,
    personnes_blessees INT,
    personnes_decedees INT,
    personnes_disparues INT,
    personnes_secourues INT,
    personnes_assistees INT,

    personnes_impliquees_sans_clandestins INT,
    personnes_decedees_sans_clandestins INT,
    personnes_disparues_sans_clandestins INT,

    nombre_aeronefs INT,
    distance_cote_metres INT,
    distance_cote_milles FLOAT,

    CONSTRAINT fk_temps     FOREIGN KEY (temps_id) REFERENCES dim_temps(temps_id),
    CONSTRAINT fk_lieu      FOREIGN KEY (lieu_id) REFERENCES dim_lieu(lieu_id),
    CONSTRAINT fk_meteo     FOREIGN KEY (meteo_id) REFERENCES dim_meteo(meteo_id),
    CONSTRAINT fk_evenement FOREIGN KEY (evenement_id) REFERENCES dim_evenement(evenement_id),
    CONSTRAINT fk_contexte  FOREIGN KEY (contexte_id) REFERENCES dim_contexte(contexte_id)
);

CREATE TABLE dim_humain (
    operation_id INT PRIMARY KEY,
    total_personnes INT,
    total_blesses INT,
    total_decedes INT,
    total_disparus INT,
    CONSTRAINT fk_op_h FOREIGN KEY (operation_id)
        REFERENCES fact_operation(operation_id)
);

CREATE TABLE dim_flotteur (
    operation_id INT PRIMARY KEY,
    total_flotteurs INT,
    nb_plaisance INT,
    nb_peche INT,
    nb_loisir INT,
    CONSTRAINT fk_op_f FOREIGN KEY (operation_id)
        REFERENCES fact_operation(operation_id)
);
