Changelog
=========

1.0.0 (Unreleased)
------------------

- #55 Stop mapping bundle entry fullUrl placeholders to SENAITE objects
- #60 Ignore the id of a Patient or Observation POSTed outside a bundle
- #54 Resolve Clients by ClientID only, rejecting duplicates and empty names
- #52 Fix the creation of a Client from an Organization
- #49 Preserve request order in transaction response bundles
- #48 Add SVG barcode attachment as FHIR's Specimen extension
- #51 Reject client-supplied bundle resource ID
- #47 Add support for ifNoneExist conditional create for Bundle
- #46 Ensure consistent Bundle identifier handling
- #44 Let bundle entries know their bundle, and keep it out of snapshots
- #40 Add external ID behavior for Contacts
- #43 Test the internal sample ID of Specimens created from bundles
- #41 Embed rendered Specimen resource in bundle response
- #42 Add SENAITE-owned reference ranges to FHIR result Observations
- #39 Fix FHIR Patient subject references in included bundles
- #38 Unify the handling of _include across search endpoints
- #32 Add support for _include=Specimen:specimen in ServiceRequest bundle
- #31 Add support for _include query parameter in ServiceRequest bundle
- #37 Expose sample ID on Specimen identifiers
- #28 Link FHIR resources without a SENAITE counterpart as secondary resources
- #33 Add keyword support for InstrumentServiceRequest and Observation
- #30 Refactor Object Ids and External Ids across FHIR resources
- #22 Improve Observation result submission validation and remarks handling
- #21 Serialize ServiceRequest Bundle timestamp as FHIR datetime
- #18 Fix bundle POST response status, error handling and None guard
- #19 Add POST /Observation support to submit Analysis results
- #17 Add ServiceRequest endpoints for SenaiteInstrumentServiceRequest resource
- #20 Fix FHIR Device search filtering and empty bundle serialization
- #15 Create FHIR instrument ServiceRequests when an instrument is assigned to an analysis
- #14 Expose SENAITE instruments as FHIR Device resources
- #11 Build Specimen resources from SENAITE Analysis Request data
- #13 Fix dropped marital status on FHIR patient import
- #12 Use additional_phone_numbers for patient phone mapping
- #10 Only emit FHIR basedOn for externally linked service requests
- #9 Validate ServiceRequest orderDetail semantics in Bundle POST
- #8 FHIR id system: decouple FHIR resource ids from SENAITE UIDs
- #5 Build DiagnosticReport resources from SENAITE report data
- #7 Move the _runtime marker from response body to Server-Timing header
- #6 Build Patient FHIR resource from underlying SENAITE patient data
- #3 Implement pollable DiagnosticReport fetch API
- #4 Fix FHIR datetime formatting with timezone offset
- #2 Implement DiagnosticReport PDF report fetch API
- #1 Implement revoke operation for ServiceRequest
- Initial version
