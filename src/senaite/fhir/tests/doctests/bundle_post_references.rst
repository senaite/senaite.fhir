FHIR Bundle POST (references to new and existing resources)
-----------------------------------------------------------

The entries of a POSTed bundle carry no `resource.id`, so the references
between them point to the `fullUrl` of the entry, in the `urn:uuid:<id>`
form. The `{Resource}/{id}` form points to a resource that already exists in
SENAITE instead, by the FHIR id SENAITE returned in the `fullUrl` of the
bundle response.

Neither form falls back to the other. Any of the following rejects the whole
bundle with 422 Unprocessable Entity:

- a `urn:uuid:<id>` reference that does not match the `fullUrl` of an entry
  of the expected type in the same bundle
- a `{Resource}/{id}` reference to a resource that does not exist in SENAITE
- a `{Resource}/{id}` reference when the same bundle has an entry of that
  resource type too, as it is ambiguous
- a `{Resource}/{id}` reference to a Specimen, which is always created new
- a `{Resource}/{id}` reference to a Practitioner that is not a Contact of
  the Client of the sample

Running this test from the buildout directory:

    bin/test test_doctests -t bundle_post_references


Test Setup
~~~~~~~~~~

Needed imports:

    >>> import copy
    >>> import json
    >>> import transaction
    >>> from pkg_resources import resource_string
    >>> from plone.app.testing import setRoles
    >>> from plone.app.testing import TEST_USER_ID
    >>> from bika.lims import api
    >>> from senaite.core.catalog import SAMPLE_CATALOG
    >>> from senaite.fhir import api as fapi
    >>> from senaite.patient.catalog import PATIENT_CATALOG

Variables:

    >>> portal = self.portal
    >>> setup = portal.setup
    >>> fhir_url = "{}/@@FHIR/r5".format(portal.absolute_url())
    >>> browser = self.getBrowser()
    >>> browser.raiseHttpErrors = False
    >>> setRoles(portal, TEST_USER_ID, ["LabManager", "Manager"])

Helpers:

    >>> raw = resource_string("senaite.fhir.tests", "data/Bundle.01.json")

    >>> def get_entry(bundle, resource_type):
    ...     matches = [e for e in bundle["entry"]
    ...                if e["resource"]["resourceType"] == resource_type]
    ...     return matches[0]

    >>> def get_service_request(bundle):
    ...     return get_entry(bundle, "ServiceRequest")["resource"]

    >>> def get_client_reference(bundle):
    ...     return get_service_request(bundle)["extension"][0]["valueReference"]

    >>> def remove_entries(bundle, *resource_types):
    ...     bundle["entry"] = [e for e in bundle["entry"]
    ...                        if e["resource"]["resourceType"]
    ...                        not in resource_types]

    >>> def post_bundle(bundle):
    ...     browser.post("{}/Bundle".format(fhir_url), json.dumps(bundle),
    ...                  content_type="application/json")
    ...     return browser.headers["Status"], json.loads(browser.contents)

    >>> def get_response_url(response, resource_type):
    ...     matches = [e["fullUrl"] for e in response["entry"]
    ...                if e["fullUrl"].startswith(resource_type + "/")]
    ...     return matches[0]

    >>> def counts():
    ...     portal._p_jar.sync()
    ...     patients = api.search({"portal_type": "Patient"}, PATIENT_CATALOG)
    ...     samples = api.search({"portal_type": "AnalysisRequest"},
    ...                          SAMPLE_CATALOG)
    ...     return len(patients), len(samples)


Setup objects
~~~~~~~~~~~~~

Same setup as `bundle_post`: the Client the bundle's Organization resolves to,
the SampleType of the Specimen and the services of the ServiceRequest:

    >>> client = api.create(portal.clients, "Client",
    ...                     Name="Royal Melbourne Hospital",
    ...                     ClientID="ORG-RMH-MEL")
    >>> sampletype = api.create(setup.sampletypes, "SampleType",
    ...                         title="Serum specimen", Prefix="SER")
    >>> labcontact = api.create(portal.bika_setup.bika_labcontacts,
    ...                         "LabContact", Firstname="Lab", Lastname="Boss")
    >>> department = api.create(setup.departments, "Department",
    ...                         title="Chemistry", Manager=labcontact)
    >>> category = api.create(setup.analysiscategories, "AnalysisCategory",
    ...                       title="Liver", Department=department)
    >>> loinc_codes = ["1742-6", "1920-8", "6768-6", "1975-2",
    ...                "1968-7", "2885-2", "1751-7", "5902-2"]
    >>> for num, code in enumerate(loinc_codes):
    ...     service = api.create(
    ...         portal.bika_setup.bika_analysisservices, "AnalysisService",
    ...         title="LFT %s" % code, Keyword="LFT%s" % num,
    ...         Category=category.UID(), ProtocolID=code)
    >>> transaction.commit()


References to the entries of the same bundle
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ServiceRequest of the fixture refers to the other entries by their
`fullUrl`:

    >>> bundle = json.loads(raw)
    >>> sr = get_service_request(bundle)
    >>> urls = [e["fullUrl"] for e in bundle["entry"]]
    >>> sr["subject"]["reference"] in urls
    True
    >>> sr["requester"]["reference"] in urls
    True
    >>> sr["specimen"][0]["reference"] in urls
    True
    >>> get_client_reference(bundle)["reference"] in urls
    True

    >>> status, response = post_bundle(bundle)
    >>> status
    '200 OK'

The response gives the FHIR id SENAITE assigned to each resource:

    >>> patient_url = get_response_url(response, "Patient")
    >>> organization_url = get_response_url(response, "Organization")
    >>> practitioner_url = get_response_url(response, "Practitioner")
    >>> specimen_url = get_response_url(response, "Specimen")

    >>> sample = api.get_object_by_uid(
    ...     fapi.get_uuid(get_response_url(
    ...         response, "ServiceRequest").split("/")[-1]).hex)
    >>> sample.getClient() == client
    True
    >>> contact = sample.getContact()


References to existing resources
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A bundle with no Patient, Organization nor Practitioner entries refers to the
ones created above by the `fullUrl` of the response. The ServiceRequest and
the Specimen get new placeholders, so a new sample is created:

    >>> before = counts()
    >>> bundle = json.loads(raw)
    >>> remove_entries(bundle, "Patient", "Organization", "Practitioner")
    >>> sr_entry = get_entry(bundle, "ServiceRequest")
    >>> sr_entry["fullUrl"] = "urn:uuid:11111111-2222-4333-8444-555555555555"
    >>> specimen_entry = get_entry(bundle, "Specimen")
    >>> specimen_entry["fullUrl"] = (
    ...     "urn:uuid:66666666-7777-4888-8999-aaaaaaaaaaaa")
    >>> sr = sr_entry["resource"]
    >>> sr["specimen"][0]["reference"] = specimen_entry["fullUrl"]
    >>> sr["subject"]["reference"] = patient_url
    >>> sr["requester"]["reference"] = practitioner_url
    >>> get_client_reference(bundle)["reference"] = organization_url

    >>> status, response = post_bundle(bundle)
    >>> status
    '200 OK'
    >>> [e["fullUrl"].split("/")[0] for e in response["entry"]]
    [u'Specimen', u'ServiceRequest']

No Patient was created, but a new sample, for the existing Client and Contact:

    >>> after = counts()
    >>> after[0] == before[0]
    True
    >>> after[1] == before[1] + 1
    True

    >>> new_sample = api.get_object_by_uid(
    ...     fapi.get_uuid(get_response_url(
    ...         response, "ServiceRequest").split("/")[-1]).hex)
    >>> new_sample == sample
    False
    >>> new_sample.getClient() == client
    True
    >>> new_sample.getContact() == contact
    True


An existing Client with a new Practitioner
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ServiceRequest can refer to an existing Client and to a Practitioner
entry of the bundle that is not known by SENAITE yet. The new Contact is
created for the Client the ServiceRequest refers to:

    >>> before = counts()
    >>> bundle = json.loads(raw)
    >>> remove_entries(bundle, "Patient", "Organization")
    >>> practitioner = get_entry(bundle, "Practitioner")["resource"]
    >>> practitioner["identifier"][0]["value"] = "PRACT-DR-NEW"
    >>> practitioner["name"][0]["family"] = "Newcomer"
    >>> get_service_request(bundle)["subject"]["reference"] = patient_url
    >>> get_client_reference(bundle)["reference"] = organization_url

    >>> status, response = post_bundle(bundle)
    >>> status
    '200 OK'
    >>> [e["response"]["status"] for e in response["entry"]
    ...  if e["fullUrl"].startswith("Practitioner/")]
    [u'201 Created']

    >>> after = counts()
    >>> after[1] == before[1] + 1
    True
    >>> new_sample = api.get_object_by_uid(
    ...     fapi.get_uuid(get_response_url(
    ...         response, "ServiceRequest").split("/")[-1]).hex)
    >>> new_contact = new_sample.getContact()
    >>> new_contact == contact
    False
    >>> new_contact.getFHIRExternalID()
    'PRACT-DR-NEW'
    >>> api.get_parent(new_contact) == client
    True


Rejection: a urn:uuid reference with no matching entry
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The issue points to the reference element of the ServiceRequest, by the
position of its entry in the bundle:

    >>> def sr_expression(path):
    ...     return "Bundle.entry[4].resource.%s.reference" % path

    >>> def get_rejection(bundle):
    ...     before = counts()
    ...     status, outcome = post_bundle(bundle)
    ...     assert status == "422 Unprocessable Entity", status
    ...     assert counts() == before, "Something was created"
    ...     return outcome["issue"][0]

    >>> def show(issue):
    ...     codes = [c["code"] for c in issue["details"].get("coding", [])]
    ...     print("%s %s %s" % (issue["code"], codes, issue["expression"][0]))
    ...     print(issue["details"]["text"])

A `urn:uuid:` reference that does not match the `fullUrl` of any entry:

    >>> unknown = "urn:uuid:0f0f0f0f-1111-4222-8333-444455556666"
    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["subject"]["reference"] = unknown
    >>> show(get_rejection(bundle))
    invalid [] Bundle.entry[4].resource.subject.reference
    No entry with fullUrl 'urn:uuid:0f0f0f0f-1111-4222-8333-444455556666' in this Bundle

The same applies to the other references:

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["requester"]["reference"] = unknown
    >>> get_rejection(bundle)["expression"] == [sr_expression("requester")]
    True

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["specimen"][0]["reference"] = unknown
    >>> get_rejection(bundle)["expression"] == [sr_expression("specimen")]
    True

    >>> bundle = json.loads(raw)
    >>> get_client_reference(bundle)["reference"] = unknown
    >>> get_rejection(bundle)["expression"] == [
    ...     sr_expression("extension[0].valueReference")]
    True

A `urn:uuid:` reference is never resolved to an existing resource, even when
it carries the FHIR id of one:

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["subject"]["reference"] = (
    ...     "urn:uuid:" + patient_url.split("/")[-1])
    >>> print(get_rejection(bundle)["details"]["text"])
    No entry with fullUrl ... in this Bundle

Nor is an entry matched by its id only, regardless of the form of its
`fullUrl`:

    >>> bundle = json.loads(raw)
    >>> patient_entry = get_entry(bundle, "Patient")
    >>> placeholder = patient_entry["fullUrl"].split(":")[-1]
    >>> patient_entry["fullUrl"] = "Patient/" + placeholder
    >>> print(get_rejection(bundle)["details"]["text"])
    No entry with fullUrl ... in this Bundle


Rejection: a urn:uuid reference to an entry of another type
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

    >>> bundle = json.loads(raw)
    >>> sr = get_service_request(bundle)
    >>> sr["subject"]["reference"] = sr["requester"]["reference"]
    >>> print(get_rejection(bundle)["details"]["text"])
    The entry with fullUrl '...' is a 'Practitioner', not a Patient

The same applies to an entry with no valid type, which is not processed:

    >>> bundle = json.loads(raw)
    >>> get_entry(bundle, "Practitioner")["resource"]["resourceType"] = ""
    >>> print(get_rejection(bundle)["details"]["text"])
    The entry with fullUrl '...' is a '', not a Practitioner


Rejection: a reference to a resource that does not exist
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A `{Resource}/{id}` reference is never resolved to an entry of the bundle, so
the placeholder of an entry is not valid in this form:

    >>> bundle = json.loads(raw)
    >>> sr = get_service_request(bundle)
    >>> placeholder = sr["subject"]["reference"].split(":")[-1]
    >>> sr["subject"]["reference"] = "Patient/" + placeholder
    >>> show(get_rejection(bundle))
    not-found [u'MSG_NO_EXIST'] Bundle.entry[4].resource.subject.reference
    Patient/... does not exist in SENAITE. Verify the logical ID or include the Patient resource in this Bundle using urn:uuid:... reference.

Nor is a resource of another type:

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["subject"]["reference"] = practitioner_url
    >>> print(get_rejection(bundle)["code"])
    not-found

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["subject"]["reference"] = (
    ...     "Patient/" + practitioner_url.split("/")[-1])
    >>> print(get_rejection(bundle)["code"])
    not-found


Rejection: an ambiguous reference
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A `{Resource}/{id}` reference is ambiguous when the bundle has an entry of
that resource type too. The fixture's Patient entry is the Patient created by
the first post, so referring to it by its FHIR id is ambiguous:

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["subject"]["reference"] = patient_url
    >>> show(get_rejection(bundle))
    conflict [u'MSG_LOCAL_FAIL'] Bundle.entry[4].resource.subject.reference
    Reference 'Patient/...' is ambiguous: Patient with this ID exists in SENAITE, but a Patient entry is also present in this Bundle. Either remove the Patient from the Bundle and use the existing resource, or remove the reference and use the urn:uuid from the Bundle entry.

Also when the Patient entry is another patient: the bundle includes a
Patient, so it is not clear which one the reference means:

    >>> bundle = json.loads(raw)
    >>> patient = get_entry(bundle, "Patient")["resource"]
    >>> for identifier in patient["identifier"]:
    ...     identifier["value"] = "MRN-SOMEONE-ELSE"
    >>> get_service_request(bundle)["subject"]["reference"] = patient_url
    >>> print(get_rejection(bundle)["code"])
    conflict

The same applies to the Organization and the Practitioner:

    >>> bundle = json.loads(raw)
    >>> get_client_reference(bundle)["reference"] = organization_url
    >>> print(get_rejection(bundle)["code"])
    conflict

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["requester"]["reference"] = (
    ...     practitioner_url)
    >>> print(get_rejection(bundle)["code"])
    conflict


Rejection: a reference to an existing Specimen
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A Specimen is stored along with the sample created for it, so the
ServiceRequest can only refer to a new one, from the same bundle:

    >>> bundle = json.loads(raw)
    >>> get_service_request(bundle)["specimen"][0]["reference"] = specimen_url
    >>> show(get_rejection(bundle))
    business-rule [u'MSG_LOCAL_FAIL'] Bundle.entry[4].resource.specimen.reference
    Specimen references must not use ResourceType/{id} format. Specimen is always created new. Reference the Specimen entry in this Bundle using urn:uuid:... instead.


Rejection: a Contact of another Client
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An existing Practitioner must be a Contact of the Client of the sample, who
would receive its results otherwise:

    >>> another_client = api.create(portal.clients, "Client",
    ...                             Name="Another Lab", ClientID="ANOTHER")
    >>> another_contact = api.create(another_client, "Contact",
    ...                              Firstname="Another", Surname="Contact")
    >>> transaction.commit()
    >>> another_url = "Practitioner/{}".format(
    ...     fapi.get_fhir_id(another_contact, "Practitioner"))

    >>> bundle = json.loads(raw)
    >>> remove_entries(bundle, "Practitioner")
    >>> get_service_request(bundle)["requester"]["reference"] = another_url
    >>> show(get_rejection(bundle))
    business-rule [u'MSG_LOCAL_FAIL'] Bundle.entry[3].resource.requester.reference
    Practitioner/... is not a contact of the Client of this ServiceRequest


References by an id linked before
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An object linked to a FHIR id before the placeholders of the bundle entries
stopped being linked keeps it, e.g. the id a client got back for its Patient
in an earlier response. A `{Resource}/{id}` reference resolves by that id too:

    >>> patient = api.get_object_by_uid(
    ...     fapi.get_uuid(patient_url.split("/")[-1]).hex)
    >>> legacy_id = "0c0c0c0c-4444-4555-8666-777788889999"
    >>> fapi.set_fhir_uids(patient, Patient=fapi.get_uuid(legacy_id).hex)
    >>> transaction.commit()

    >>> bundle = json.loads(raw)
    >>> remove_entries(bundle, "Patient")
    >>> get_service_request(bundle)["subject"]["reference"] = (
    ...     "Patient/" + legacy_id)
    >>> status, response = post_bundle(bundle)
    >>> status
    '200 OK'

    >>> new_sample = api.get_object_by_uid(
    ...     fapi.get_uuid(get_response_url(
    ...         response, "ServiceRequest").split("/")[-1]).hex)
    >>> mrn = new_sample.getField("MedicalRecordNumber").get(new_sample)
    >>> mrn.get("value") == patient.getMRN()
    True
