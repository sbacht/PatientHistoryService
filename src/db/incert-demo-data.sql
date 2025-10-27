-- PostgreSQL full clinical sample data
-- Realistic dataset: 3 patients, 3 visits each, observations, diagnoses, medications, allergies, consent
-- 30 codes from ICD-10, SNOMED-CT, LOINC

-- === Code Systems ===
INSERT INTO code_system (id, name, url, version) VALUES
('11111111-1111-1111-1111-111111111111', 'ICD-10', 'https://icd.who.int/browse10/2019/en', '2019'),
('22222222-2222-2222-2222-222222222222', 'SNOMED-CT', 'http://snomed.info/sct', '2025-10'),
('33333333-3333-3333-3333-333333333333', 'LOINC', 'https://loinc.org', '2.78');

-- === Codes (30 sample codes) ===
INSERT INTO code (id, system_id, code, display) VALUES
('a1111111-1111-1111-1111-111111111111','11111111-1111-1111-1111-111111111111','I10','Essential (primary) hypertension'),
('a1111111-1111-1111-1111-111111111112','11111111-1111-1111-1111-111111111111','J20','Acute bronchitis'),
('a1111111-1111-1111-1111-111111111113','11111111-1111-1111-1111-111111111111','F41.1','Generalized anxiety disorder'),
('a1111111-1111-1111-1111-111111111114','11111111-1111-1111-1111-111111111111','M17.0','Osteoarthritis of knee'),
('a1111111-1111-1111-1111-111111111115','11111111-1111-1111-1111-111111111111','G44.1','Vascular headache'),
('b2222222-2222-2222-2222-222222222221','22222222-2222-2222-2222-222222222222','386661006','Cough'),
('b2222222-2222-2222-2222-222222222222','22222222-2222-2222-2222-222222222222','248536006','Fatigue'),
('b2222222-2222-2222-2222-222222222223','22222222-2222-2222-2222-222222222222','444814009','Headache'),
('b2222222-2222-2222-2222-222222222224','22222222-2222-2222-2222-222222222222','271327008','Insomnia'),
('b2222222-2222-2222-2222-222222222225','22222222-2222-2222-2222-222222222222','263495000','Knee pain'),
('c3333333-3333-3333-3333-333333333331','33333333-3333-3333-3333-333333333333','8310-5','Body temperature'),
('c3333333-3333-3333-3333-333333333332','33333333-3333-3333-3333-333333333333','8480-6','Systolic blood pressure'),
('c3333333-3333-3333-3333-333333333333','33333333-3333-3333-3333-333333333333','8462-4','Diastolic blood pressure'),
('c3333333-3333-3333-3333-333333333334','33333333-3333-3333-3333-333333333333','8311-3','Oral temperature'),
('c3333333-3333-3333-3333-333333333335','33333333-3333-3333-3333-333333333333','8302-2','Height'),
('c3333333-3333-3333-3333-333333333336','33333333-3333-3333-3333-333333333333','29463-7','Weight'),
('c3333333-3333-3333-3333-333333333337','33333333-3333-3333-3333-333333333333','8306-3','Body mass index'),
('c3333333-3333-3333-3333-333333333338','33333333-3333-3333-3333-333333333333','8315-0','Heart rate'),
('c3333333-3333-3333-3333-333333333339','33333333-3333-3333-3333-333333333333','8867-4','Respiratory rate'),
('c3333333-3333-3333-3333-333333333340','33333333-3333-3333-3333-333333333333','9279-1','Oxygen saturation'),
('b2222222-2222-2222-2222-222222222226','22222222-2222-2222-2222-222222222222','162397003','Anxiety'),
('b2222222-2222-2222-2222-222222222227','22222222-2222-2222-2222-222222222222','386661007','Fatigue mild'),
('b2222222-2222-2222-2222-222222222228','22222222-2222-2222-2222-222222222222','25064002','Hypertension'),
('b2222222-2222-2222-2222-222222222229','22222222-2222-2222-2222-222222222222','65363002','Arthritis'),
('b2222222-2222-2222-2222-222222222230','22222222-2222-2222-2222-222222222222','267064002','Migraine'),
('b2222222-2222-2222-2222-222222222231','22222222-2222-2222-2222-222222222222','386661008','Headache chronic'),
('b2222222-2222-2222-2222-222222222232','22222222-2222-2222-2222-222222222222','271327009','Insomnia severe'),
('b2222222-2222-2222-2222-222222222233','22222222-2222-2222-2222-222222222222','263496000','Knee pain right');

-- === Practitioners ===
INSERT INTO practitioner (id, username, given_name, family_name, role) VALUES
('aaa11111-aaaa-1111-aaaa-111111aaaa11','dr_smith','Alice','Smith','physician'),
('aaa11111-aaaa-1111-aaaa-111111aaaa12','dr_khan','Omar','Khan','physician');

-- === Organizations ===
INSERT INTO organization (id, name, type) VALUES
('org11111-1111-1111-1111-111111111111','Munich Family Clinic','clinic'),
('org11111-1111-1111-1111-111111111112','Bavaria Health Center','hospital');

-- === Locations ===
INSERT INTO location (id, organization_id, name, type) VALUES
('loc11111-1111-1111-1111-111111111111','org11111-1111-1111-1111-111111111111','Clinic Main Room','consultation'),
('loc11111-1111-1111-1111-111111111112','org11111-1111-1111-1111-111111111112','Hospital Room 5','consultation');

-- === Patients ===
INSERT INTO patient (id, given_name, family_name, birth_date, gender) VALUES
('pat11111-1111-1111-1111-111111111111','John','Müller','1985-04-12','male'),
('pat11111-1111-1111-1111-111111111112','Maria','Schneider','1992-09-01','female'),
('pat11111-1111-1111-1111-111111111113','David','Lehmann','1978-11-25','male');

-- === Patient Identifiers ===
INSERT INTO patient_identifier (id, patient_id, system, value, assigner, is_primary) VALUES
('pid11111-1111-1111-1111-111111111111','pat11111-1111-1111-1111-111111111111','national_id','123456789','gov',true),
('pid11111-1111-1111-1111-111111111112','pat11111-1111-1111-1111-111111111112','national_id','987654321','gov',true),
('pid11111-1111-1111-1111-111111111113','pat11111-1111-1111-1111-111111111113','national_id','112233445','gov',true);

-- === Encounters (3 per patient) ===
INSERT INTO encounter (id, patient_id, practitioner_id, organization_id, location_id, start_time, end_time, type, reason, outcome_status, outcome_confidence, outcome_reason) VALUES
('enc11111-1111-1111-1111-111111111111','pat11111-1111-1111-1111-111111111111','aaa11111-aaaa-1111-aaaa-111111aaaa11','org11111-1111-1111-1111-111111111111','loc11111-1111-1111-1111-111111111111',NOW() - interval '60 days',NOW() - interval '60 days' + interval '30 minutes','consultation','Annual check-up','healthy',0.95,'Normal exam'),
('enc11111-1111-1111-1111-111111111112','pat11111-1111-1111-1111-111111111111','aaa11111-aaaa-1111-aaaa-111111aaaa11','org11111-1111-1111-1111-111111111111','loc11111-1111-1111-1111-111111111111',NOW() - interval '30 days',NOW() - interval '30 days' + interval '40 minutes','consultation','Cough and fatigue','not_healthy',0.85,'Mild bronchitis'),
('enc11111-1111-1111-1111-111111111113','pat11111-1111-1111-1111-111111111111','aaa11111-aaaa-1111-aaaa-111111aaaa11','org11111-1111-1111-1111-111111111111','loc11111-1111-1111-1111-111111111111',NOW() - interval '5 days',NOW() - interval '5 days' + interval '30 minutes','follow-up','Post-bronchitis review','healthy',0.9,'Recovered'),
('enc11111-1111-1111-1111-111111111114','pat11111-1111-1111-1111-111111111112','aaa11111-aaaa-1111-aaaa-111111aaaa11','org11111-1111-1111-1111-111111111111','loc11111-1111-1111-1111-111111111111',NOW() - interval '90 days',NOW() - interval '90 days' + interval '45 minutes','consultation','Headache and stress','not_healthy',0.8,'Tension headache'),
('enc11111-1111-1111-1111-111111111115','pat11111-1111-1111-1111-111111111112','aaa11111-aaaa-1111-aaaa-111111aaaa11','org11111-1111-1111-1111-111111111111','loc11111-1111-1111-1111-111111111111',NOW() - interval '60 days',NOW() - interval '60 days' + interval '40 minutes','consultation','Sleep disturbance','not_healthy',0.7,'Mild anxiety'),
('enc11111-1111-1111-1111-111111111116','pat11111-1111-1111-1111-111111111112','aaa11111-aaaa-1111-aaaa-111111aaaa11','org11111-1111-1111-1111-111111111111','loc11111-1111-1111-1111-111111111111',NOW() - interval '10 days',NOW() - interval '10 days' + interval '30 minutes','follow-up','Better mood','healthy',0.9,'Recovered with therapy'),
('enc11111-1111-1111-1111-111111111117','pat11111-1111-1111-1111-111111111113','aaa11111-aaaa-1111-aaaa-111111aaaa12','org11111-1111-1111-1111-111111111112','loc11111-1111-1111-1111-111111111112',NOW() - interval '120 days',NOW() - interval '120 days' + interval '30 minutes','consultation','Knee pain','not_healthy',0.85,'Arthritis suspected'),
('enc11111-1111-1111-1111-111111111118','pat11111-1111-1111-1111-111111111113','aaa11111-aaaa-1111-aaaa-111111aaaa12','org11111-1111-1111-1111-111111111112','loc11111-1111-1111-1111-111111111112',NOW() - interval '60 days',NOW() - interval '60 days' + interval '45 minutes','consultation','MRI follow-up','not_healthy',0.9,'Confirmed mild arthritis'),
('enc11111-1111-1111-1111-111111111119','pat11111-1111-1111-1111-111111111113','aaa11111-aaaa-1111-aaaa-111111aaaa12','org11111-1111-1111-1111-111111111112','loc11111-1111-1111-1111-111111111112',NOW() - interval '7 days',NOW() - interval '7 days' + interval '30 minutes','follow-up','Mobility improved','healthy',0.85,'Responding well to treatment');

-- === Observations (Vitals) ===
INSERT INTO observation (id, encounter_id, patient_id, code_id, value_numeric, unit, taken_at, performer_id, interpretation) VALUES
('obs11111-1111-1111-1111-111111111111','enc11111-1111-1111-1111-111111111111','pat11111-1111-1111-1111-111111111111','c3333333-3333-3333-3333-333333333331',36.7,'C','2025-10-01 09:00','aaa11111-aaaa-1111-aaaa-111111aaaa11','normal'),
('obs11111-1111-1111-1111-111111111112','enc11111-1111-1111-1111-111111111111','pat11111-1111-1111-1111-111111111111','c3333333-3333-3333-3333-333333333332',120,'mmHg','2025-10-01 09:05','aaa11111-aaaa-1111-aaaa-111111aaaa11','high'),
('obs11111-1111-1111-1111-111111111113','enc11111-1111-1111-1111-111111111112','pat11111-1111-1111-1111-111111111111','c3333333-3333-3333-3333-333333333338',80,'bpm','2025-10-30 10:00','aaa11111-aaaa-1111-aaaa-111111aaaa11','normal');

-- === Assessments ===
INSERT INTO assessment (id, encounter_id, patient_id, practitioner_id, code_id, certainty, onset_date, resolved, note) VALUES
('ass11111-1111-1111-1111-111111111111','enc11111-1111-1111-1111-111111111112','pat11111-1111-1111-1111-111111111111','aaa11111-aaaa-1111-aaaa-111111aaaa11','a1111111-1111-1111-1111-111111111112','confirmed','2025-09-30',false,'Acute bronchitis'),
('ass11111-1111-1111-1111-111111111112','enc11111-1111-1111-1111-111111111115','pat11111-1111-1111-1111-111111111112','aaa11111-aaaa-1111-aaaa-111111aaaa11','a1111111-1111-1111-1111-111111111113','suspected','2025-08-01',false,'Anxiety related to sleep disturbance');

-- === Problem List ===
INSERT INTO problem (id, patient_id, code_id, clinical_status, recorded_date, note) VALUES
('prob
