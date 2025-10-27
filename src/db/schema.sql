-- === Extensions ===
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- === Code systems (ICD-10, SNOMED, LOINC) ===
CREATE TABLE code_system (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL UNIQUE,
    url TEXT,
    version TEXT
);

CREATE TABLE code (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    system_id UUID REFERENCES code_system(id) ON DELETE RESTRICT,
    code TEXT NOT NULL,
    display TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE(system_id, code)
);

-- === Patients ===
CREATE TABLE patient (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    given_name TEXT NOT NULL,
    family_name TEXT NOT NULL,
    birth_date DATE,
    gender TEXT CHECK (gender IN ('male','female','other','unknown')),
    contact JSONB,
    is_deceased BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE patient_identifier (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    system TEXT,         -- national ID, hospital MRN, etc.
    value TEXT,
    assigner TEXT,
    valid_from TIMESTAMPTZ,
    valid_to TIMESTAMPTZ,
    is_primary BOOLEAN DEFAULT FALSE,
    UNIQUE(patient_id, system, value)
);

-- === Practitioners ===
CREATE TABLE practitioner (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username TEXT UNIQUE,
    given_name TEXT,
    family_name TEXT,
    role TEXT, -- physician, nurse, admin
    contact JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- === Organizations and Locations ===
CREATE TABLE organization (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    type TEXT,
    contact JSONB
);

CREATE TABLE location (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organization(id),
    name TEXT,
    type TEXT,
    details JSONB
);

-- === Encounters (visits/interactions) ===
CREATE TABLE encounter (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    practitioner_id UUID REFERENCES practitioner(id),
    organization_id UUID REFERENCES organization(id),
    location_id UUID REFERENCES location(id),
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ,
    type TEXT, -- consultation, telehealth, home_visit
    reason TEXT,
    outcome_status TEXT CHECK (outcome_status IN ('healthy','not_healthy','partial','unknown')) DEFAULT 'unknown',
    outcome_confidence NUMERIC CHECK (outcome_confidence >= 0 AND outcome_confidence <= 1),
    outcome_reason TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted BOOLEAN DEFAULT FALSE
);

-- === Observations (vitals, labs, findings) ===
CREATE TABLE observation (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    encounter_id UUID REFERENCES encounter(id) ON DELETE CASCADE,
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    code_id UUID REFERENCES code(id), -- LOINC/SNOMED
    value_numeric NUMERIC,
    value_text TEXT,
    value_json JSONB,
    unit TEXT,
    taken_at TIMESTAMPTZ DEFAULT NOW(),
    performer_id UUID REFERENCES practitioner(id),
    interpretation TEXT, -- normal, high, low
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- === Assessments / Diagnoses ===
CREATE TABLE assessment (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    encounter_id UUID REFERENCES encounter(id) ON DELETE CASCADE,
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    practitioner_id UUID REFERENCES practitioner(id),
    code_id UUID REFERENCES code(id), -- diagnosis code
    certainty TEXT CHECK (certainty IN ('confirmed','suspected','differential','resolved','unknown')) DEFAULT 'unknown',
    onset_date DATE,
    resolved BOOLEAN DEFAULT FALSE,
    note TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- === Problem list (longitudinal) ===
CREATE TABLE problem (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    code_id UUID REFERENCES code(id),
    clinical_status TEXT CHECK (clinical_status IN ('active','inactive','resolved')) DEFAULT 'active',
    recorded_date TIMESTAMPTZ DEFAULT NOW(),
    resolved_date TIMESTAMPTZ,
    note TEXT
);

-- === Medications ===
CREATE TABLE medication_statement (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    practitioner_id UUID REFERENCES practitioner(id),
    medication TEXT,
    dosage JSONB,
    start_date DATE,
    end_date DATE,
    status TEXT CHECK (status IN ('active','completed','stopped','on_hold')) DEFAULT 'active',
    note TEXT
);

-- === Allergies / Intolerances ===
CREATE TABLE allergy_intolerance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    substance TEXT,
    reaction TEXT,
    severity TEXT CHECK (severity IN ('mild','moderate','severe','unknown')) DEFAULT 'unknown',
    recorded_date TIMESTAMPTZ DEFAULT NOW()
);

-- === Consent / Access control ===
CREATE TABLE consent (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patient(id) ON DELETE CASCADE,
    scope TEXT, -- treatment, research
    actors JSONB, -- who is granted/refused access
    permitted BOOLEAN DEFAULT TRUE,
    valid_from TIMESTAMPTZ DEFAULT NOW(),
    valid_to TIMESTAMPTZ,
    note TEXT
);

-- === Audit / Logging ===
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_name TEXT NOT NULL,
    record_id UUID,
    action TEXT NOT NULL, -- INSERT, UPDATE, DELETE, ACCESS
    performed_by UUID,
    performed_at TIMESTAMPTZ DEFAULT NOW(),
    detail JSONB
);

-- === Trigger for automatic updated_at ===
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_patient_updated_at BEFORE UPDATE ON patient
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_encounter_updated_at BEFORE UPDATE ON encounter
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- === Indexes for performance ===
CREATE INDEX idx_encounter_patient_time ON encounter(patient_id, start_time DESC);
CREATE INDEX idx_encounter_outcome_status ON encounter(outcome_status);
CREATE INDEX idx_observation_patient_time ON observation(patient_id, taken_at DESC);
CREATE INDEX idx_assessment_patient ON assessment(patient_id);
