FHIR Patient POST
-----------------

A Patient resource POSTed on its own, outside a Bundle, creates or updates
its counterpart Patient in SENAITE. The logical id of the resource is
assigned by SENAITE: the `id` of the POSTed resource, if any, is ignored, and
the response is the Patient resource with the id assigned by SENAITE.

Running this test from the buildout directory:

    bin/test test_doctests -t patient_post


Test Setup
~~~~~~~~~~

Needed imports:

    >>> import json
    >>> import transaction
    >>> from bika.lims import api
    >>> from plone.app.testing import setRoles
    >>> from plone.app.testing import TEST_USER_ID
    >>> from senaite.fhir import api as fapi

Variables:

    >>> portal = self.portal
    >>> portal_url = portal.absolute_url()
    >>> fhir_url = "{}/@@FHIR/r5".format(portal_url)
    >>> browser = self.getBrowser()
    >>> setRoles(portal, TEST_USER_ID, ["LabManager", "Manager"])
    >>> transaction.commit()

A Patient resource, with an MRN as its external identifier:

    >>> MRN_SYSTEM = "https://fhir.senaite.org/NamingSystem/patient-mrn"
    >>> def patient_resource(mrn, **kwargs):
    ...     resource = {
    ...         "resourceType": "Patient",
    ...         "identifier": [{
    ...             "use": "secondary",
    ...             "system": MRN_SYSTEM,
    ...             "value": mrn,
    ...         }],
    ...         "name": [{"use": "official", "family": "Nguyen",
    ...                   "given": ["Van"]}],
    ...         "telecom": [{"system": "phone", "value": "+61 3 9000 0002",
    ...                      "use": "mobile"}],
    ...         "gender": "female",
    ...         "birthDate": "1990-05-15",
    ...     }
    ...     resource.update(kwargs)
    ...     return resource

Helpers to post a Patient and to get the Patients with a given MRN:

    >>> def post_patient(payload):
    ...     browser.post("{}/Patient".format(fhir_url), json.dumps(payload),
    ...                  content_type="application/json")
    ...     return json.loads(browser.contents)

    >>> def patients_with_mrn(mrn):
    ...     portal._p_jar.sync()
    ...     return [obj for obj in portal.patients.objectValues()
    ...             if api.get_portal_type(obj) == "Patient"
    ...             and obj.getMRN() == mrn]


Patient with id
~~~~~~~~~~~~~~~

The `id` of the posted resource is ignored, without error:

    >>> posted_id = "7d9cc7a8-d07c-4bb6-b2b0-f30602f003bf"
    >>> payload = patient_resource("654321", id=posted_id)
    >>> resource = post_patient(payload)
    >>> browser.headers["Status"]
    '201 Created'

A Patient is created:

    >>> patients = patients_with_mrn("654321")
    >>> len(patients)
    1
    >>> patient = patients[0]
    >>> patient.getFirstname()
    'Van'

The response is the Patient resource, not a Bundle:

    >>> resource["resourceType"]
    u'Patient'

Its id is the one assigned by SENAITE, not the posted one:

    >>> resource["id"] == posted_id
    False
    >>> resource["id"] == fapi.get_fhir_id(patient, "Patient")
    True

The posted id is not linked to the Patient, so it cannot be used to find it:

    >>> fapi.get_object_by_fhir_uid(posted_id, default=None) is None
    True

The Patient is read back with the id of the response:

    >>> browser.open("{}/Patient/{}".format(fhir_url, resource["id"]))
    >>> json.loads(browser.contents)["id"] == resource["id"]
    True


Patient without id
~~~~~~~~~~~~~~~~~~

A Patient resource without `id` is accepted too:

    >>> payload = patient_resource("765432")
    >>> "id" in payload
    False
    >>> resource = post_patient(payload)
    >>> browser.headers["Status"]
    '201 Created'

    >>> patients = patients_with_mrn("765432")
    >>> len(patients)
    1
    >>> resource["resourceType"]
    u'Patient'
    >>> resource["id"] == fapi.get_fhir_id(patients[0], "Patient")
    True


Existing Patient
~~~~~~~~~~~~~~~~

Posting a Patient with the MRN of an existing one updates it, whatever the
posted id. The response has the id the Patient already had:

    >>> payload = patient_resource(
    ...     "654321", id="bbbbbbbb-bbbb-5bbb-9bbb-bbbbbbbbbbbb",
    ...     telecom=[{"system": "phone", "value": "+61 3 9444 5555",
    ...               "use": "home"}])
    >>> resource = post_patient(payload)
    >>> browser.headers["Status"]
    '200 OK'

    >>> patients = patients_with_mrn("654321")
    >>> len(patients)
    1
    >>> patients[0] == patient
    True
    >>> patient.getPhone()
    '+61 3 9444 5555'

    >>> resource["id"] == fapi.get_fhir_id(patient, "Patient")
    True
    >>> fapi.get_object_by_fhir_uid(
    ...     "bbbbbbbb-bbbb-5bbb-9bbb-bbbbbbbbbbbb", default=None) is None
    True
