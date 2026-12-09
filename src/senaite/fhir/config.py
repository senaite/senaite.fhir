# -*- coding: utf-8 -*-

FHIR_BASE_URL = "https://fhir.senaite.org"
FHIR_STORAGE_KEY = "senaite.fhir.storage"
SPECIMEN_BARCODE_EXTENSION_URL = (
    "https://fhir.senaite.org/StructureDefinition/SenaiteSpecimenBarcode"
)
CLIENT_EXTENSION_URL = (
    "https://fhir.senaite.org/StructureDefinition/SenaiteClient"
)
# prefix of the references to the entries of the same bundle, by fullUrl
URN_UUID_PREFIX = "urn:uuid:"

# system of the codes for the details of an OperationOutcome issue
OPERATION_OUTCOME_SYSTEM = (
    "http://terminology.hl7.org/CodeSystem/operation-outcome"
)

# Ids of the NamingSystems of the resources' identifiers: the internal one
# (`use="usual"`), assigned by SENAITE, and the external one
# (`use="secondary"`), assigned by the API consumer.
# https://fhir.senaite.org/identifiers.html
ANALYSIS_ID_SYSTEM = "analysis-id"
CLIENT_SAMPLE_ID_SYSTEM = "client-sample-id"
DEVICE_ID_SYSTEM = "device-id"
ORGANIZATION_EXTERNAL_ID_SYSTEM = "organization-external-id"
ORGANIZATION_ID_SYSTEM = "organization-id"
PATIENT_ID_SYSTEM = "patient-id"
PATIENT_MRN_SYSTEM = "patient-mrn"
PRACTITIONER_EXTERNAL_ID_SYSTEM = "practitioner-external-id"
PRACTITIONER_ID_SYSTEM = "practitioner-id"
SAMPLE_ID_SYSTEM = "sample-id"

# Key of the content dict that IFHIRToContent converters use to hand over the
# secondary FHIR resources of the object being created or updated
SECONDARY_RESOURCES_KEY = "_fhir_secondary_resources"

# Mapping of FHIR resource type -> SENAITE portal type for objects that carry
# a separate FHIR resource ID (e.g. Patient, Specimen, etc.)
FHIR_RESOURCE_TO_PORTAL_TYPE = (
    ("Patient", "Patient"),
    ("Organization", "Client"),
    ("Practitioner", "Contact"),
    ("Observation", "Analysis"),
    ("DiagnosticReport", "ResultsReport"),
    ("Specimen", "SampleType"),
    ("ServiceRequest", "AnalysisRequest"),
    ("Device", "Instrument"),
)

SYSTEM_CODES = (
    ("AnalysisProfile", "http://loinc.org"),
    ("AnalysisService", "http://loinc.org"),
    ("Specimen", "http://snomed.info/sct"),
    ("SamplePoint", "http://snomed.info/sct"),
)

UCUM_SYSTEM = "http://unitsofmeasure.org"

SERVICE_REQUEST_STATUSES = (
    # mapping between Sample status and ServiceRequest's FHIR statuses
    # FHIR ValueSet: draft | active | on-hold | revoked | completed |
    #                entered-in-error | unknown
    # https://hl7.org/fhir/R5/valueset-request-status.html
    ("sample_received", "active"),
    ("to_be_verified", "active"),
    ("published", "completed"),
    ("invalid", "entered-in-error"),
    ("rejected", "revoked"),
    ("cancelled", "revoked"),
    ("retracted", "entered-in-error"),
    ("dispatched", "completed"),
    # Default status if no match
    (None, "active")
)

INSTRUMENT_SERVICE_REQUEST_STATUSES = (
    # mapping between Analysis status and its instrument-scoped
    # ServiceRequest's (SenaiteInstrumentServiceRequest, intent=filler-order)
    # FHIR statuses
    # FHIR ValueSet: draft | active | on-hold | revoked | completed |
    #                entered-in-error | unknown
    # https://hl7.org/fhir/R5/codesystem-request-status.html
    ("registered", "active"),
    ("unassigned", "active"),
    ("assigned", "active"),
    ("to_be_verified", "active"),
    ("verified", "completed"),
    ("published", "completed"),
    ("retracted", "entered-in-error"),
    ("rejected", "revoked"),
    ("cancelled", "revoked"),
    # Default status if no match
    (None, "active"),
)

DIAGNOSTIC_REPORT_STATUSES = (
    # mapping between Sample status and DiagnosticReport's FHIR statuses
    # IMPORTANT: Note that SENAITE relies on Sample's status instead of the
    #            status of the ResultsReport!
    # FHIR ValueSet: registered | partial | preliminary | modified | final |
    #                amended | corrected | appended | cancelled |
    #                entered-in-error | unknown
    # https://hl7.org/fhir/R5/valueset-diagnostic-report-status.html
    ("sample_registered", None),
    ("scheduled_sampling", None),
    ("to_be_sampled", None),
    ("sample_due", None),
    ("sample_received", "preliminary"),
    ("to_be_verified", "preliminary"),
    ("to_be_preserved", None),
    ("verified", "preliminary"),
    ("published", "final"),
    ("rejected", "cancelled"),
    ("invalid", "entered-in-error"),
    ("cancelled", "cancelled"),
    ("dispatched", None),
    # Default status if no match
    (None, "registered"),
)

OBSERVATION_STATUSES = (
    # mapping between Analysis status and Observation's FHIR statuses
    # FHIR ValueSet: registered | preliminary | final | amended | corrected |
    #                cancelled | entered-in-error | unknown
    # https://hl7.org/fhir/R5/valueset-observation-status.html
    ("registered", "registered"),
    ("unassigned", "registered"),
    ("assigned", "registered"),
    ("cancelled", "cancelled"),
    ("to_be_verified", "preliminary"),
    ("retracted", "entered-in-error"),
    ("rejected", "cancelled"),
    ("verified", "preliminary"),
    ("published", "final"),
    # Default status if no match
    (None, "registered")
)

SPECIMEN_STATUSES = (
    # mapping between Sample status and Specimen's FHIR statuses
    # FHIR ValueSet: available | unavailable | unsatisfactory |
    #                entered-in-error
    # https://hl7.org/fhir/R5/valueset-specimen-status.html
    ("invalid", "entered-in-error"),
    ("rejected", "unsatisfactory"),
    ("cancelled", "unavailable"),
    # Default status if no match
    (None, "available"),
)

# Elements of a secondary FHIR resource that are owned by SENAITE. The stored
# snapshot keeps what the consumer submitted, but these elements are always
# taken from the live content when the resource is read. For `extension`,
# only the extensions SENAITE synthesizes are owned (matched by url): the
# others in the snapshot are kept
SERVER_OWNED_ELEMENTS = (
    ("Specimen", ("identifier", "status", "extension")),
)

ANALYSIS_REPORTABLE_STATUSES = (
    # Analyses that are in this status will be reported as Observations
    "to_be_verified",
    "verified",
    "published",
)

DEFAULT_REPORT_PROFILE_CODE = {
    # TODO Make the default DiagnosticReport code configurable in setup
    # Default DiagnosticReport code for when the number of profiles/panels
    # assigned to a sample are different from 1
    "text": "Relevant diagnostic tests/laboratory data note",
    "coding": [{
        "code": "30954-2",
        "system": "http://loinc.org",
        "display": "Relevant diagnostic tests/laboratory data note"
      }]
}


DEFAULT_INSTRUMENT_SERVICE_REQUEST_CATEGORY = {
    "coding": [{
        "system": "http://snomed.info/sct",
        "code": "108252007",
        "display": "Laboratory procedure",
    }],
    "text": "Laboratory procedure",
}

DEFAULT_BUNDLE_PAGE_COUNT = 10

# Maps the resource type each search endpoint matches on to the `_include`
# specs it supports, along with the reference field each spec resolves. They
# are declared per resource type because a reference field only makes sense
# for the resource the endpoint matches on
INCLUDE_REFERENCE_FIELDS = (
    ("ServiceRequest", {
        "Patient:subject": "subject",
        "Specimen:specimen": "specimen",
    }),
    ("DiagnosticReport", {
        "Observation:result": "result",
    }),
)


# Extension carried on Quantity.value's primitive element to preserve the
# number of decimal places supplied by an instrument
QUANTITY_PRECISION_EXTENSION_URL = (
    "http://hl7.org/fhir/StructureDefinition/quantity-precision"
)
