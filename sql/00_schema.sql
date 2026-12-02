-- One row per respondent, loaded from data/processed/clean_respondents.csv.
-- Flags are 0/1, NULL means "don't know" or not asked. wgt is the survey weight.
DROP TABLE IF EXISTS respondents;

CREATE TABLE respondents (
    respondent_id           bigint PRIMARY KEY,
    wgt                     double precision NOT NULL CHECK (wgt > 0),
    is_female               smallint NOT NULL,
    age                     smallint NOT NULL,
    age_band                text NOT NULL,
    education               text,
    income_quintile         smallint NOT NULL,
    poorest_40              smallint NOT NULL,
    is_rural                smallint NOT NULL,
    in_workforce            smallint NOT NULL,
    owns_mobile             smallint NOT NULL,
    has_internet            smallint,
    account                 smallint NOT NULL,
    account_fin             smallint NOT NULL,
    account_mob             smallint NOT NULL,
    account_type            text NOT NULL,
    saved                   smallint NOT NULL,
    saved_fin_inst          smallint,
    saved_informal_club     smallint,
    borrowed                smallint NOT NULL,
    borrowed_fin_inst       smallint,
    borrowed_family_friends smallint,
    any_digital_payment     smallint NOT NULL,
    merchant_digital_payment smallint NOT NULL,
    reason_far              smallint,
    reason_expensive        smallint,
    reason_documents        smallint,
    reason_trust            smallint,
    reason_religion         smallint,
    reason_lack_money       smallint,
    reason_family_has       smallint,
    reason_no_need          smallint
);
