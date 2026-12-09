FHIR external ID of Contacts
----------------------------

`senaite.fhir` extends `Contact` with the `IExtendedContactBehavior`
behavior, that adds the `fhir_external_id` field: the identifier assigned
to the practitioner (`use=secondary`) by the system of the FHIR API consumer.
The field is indexed in the contacts catalog, so a `Practitioner` can be
matched to its counterpart Contact.

See https://fhir.senaite.org/identifiers.html

This test covers the install, upgrades and uninstall of the behavior and the
index, their restore after the upgrade steps of `senaite.core`, and the
accessors of the field. The matching of a `Practitioner` to a Contact is
covered by `bundle_post.rst`.

Running this test from the buildout directory:

    bin/test test_doctests -t contact_behavior


Test Setup
~~~~~~~~~~

Needed imports:

    >>> from bika.lims import api
    >>> from plone.app.testing import setRoles
    >>> from plone.app.testing import TEST_USER_ID
    >>> from plone.autoform.interfaces import IFormFieldProvider
    >>> from Products.GenericSetup.tool import UNKNOWN
    >>> from senaite.core.catalog import CONTACT_CATALOG
    >>> from senaite.core.events import AfterUpgradeStepEvent
    >>> from senaite.fhir import setuphandlers
    >>> from senaite.fhir.behaviors.contact import IExtendedContactBehavior
    >>> from senaite.fhir.upgrade.v01_00_000 import restore_contact_behavior
    >>> from senaite.fhir.upgrade.v01_00_000 import setup_contact_behavior
    >>> from zope.event import notify

Variables:

    >>> portal = self.portal
    >>> setup_tool = api.get_tool("portal_setup")
    >>> fti = api.get_tool("portal_types").getTypeInfo("Contact")
    >>> catalog = api.get_tool(CONTACT_CATALOG)
    >>> behavior_id = "senaite.fhir.contact.IExtendedContactBehavior"
    >>> profile = "senaite.fhir:default"
    >>> setRoles(portal, TEST_USER_ID, ["LabManager", "Manager"])

Functions:

    >>> def clear_index():
    ...     catalog._catalog.getIndex("fhir_external_id").clear()

    >>> def search_contact():
    ...     brains = api.search(query, CONTACT_CATALOG)
    ...     return [api.get_object(brain) for brain in brains] == [contact]


Install
~~~~~~~

The behavior is assigned to the `Contact` type on install:

    >>> behavior_id in fti.behaviors
    True

It provides the form fields, so `fhir_external_id` is displayed in the edit
form of the Contact:

    >>> IFormFieldProvider.providedBy(IExtendedContactBehavior)
    True
    >>> "fhir_external_id" in IExtendedContactBehavior.names()
    True

And the index is added to the contacts catalog:

    >>> "fhir_external_id" in catalog.indexes()
    True

Assigning the behaviors again does not add the behavior twice:

    >>> setuphandlers.setup_behaviors(portal)
    >>> list(fti.behaviors).count(behavior_id)
    1


Accessors
~~~~~~~~~

Create a Contact:

    >>> client = api.create(portal.clients, "Client",
    ...                     Name="Behavior Lab", ClientID="BHV")
    >>> contact = api.create(client, "Contact",
    ...                      Firstname="Rita", Surname="Mohale")

The Contact has no external ID by default:

    >>> contact.getFHIRExternalID() is None
    True

The field is a `TextLineField`: the value is stored as unicode, with leading
and trailing whitespaces removed, and returned as UTF-8 encoded bytes, as the
other accessors of the Contact do:

    >>> contact.setFHIRExternalID(u"  PRACT-RITA-MOHALE  ")
    >>> contact.getFHIRExternalID()
    'PRACT-RITA-MOHALE'

The field is also accessible through the behavior:

    >>> behavior = IExtendedContactBehavior(contact)
    >>> behavior.fhir_external_id
    'PRACT-RITA-MOHALE'
    >>> behavior.fhir_external_id = u"PRACT-R-MOHALE"
    >>> contact.getFHIRExternalID()
    'PRACT-R-MOHALE'

Once reindexed, the Contact can be searched by it:

    >>> contact.reindexObject()
    >>> query = {"fhir_external_id": "PRACT-R-MOHALE"}
    >>> brains = api.search(query, CONTACT_CATALOG)
    >>> [api.get_object(brain) for brain in brains] == [contact]
    True


Upgrade
~~~~~~~

Simulate a site from before the upgrade step, without behavior and index:

    >>> setuphandlers.remove_behaviors(portal)
    >>> behavior_id in fti.behaviors
    False
    >>> catalog.delIndex("fhir_external_id")
    >>> "fhir_external_id" in catalog.indexes()
    False

Run the upgrade step:

    >>> setup_contact_behavior(setup_tool)
    >>> behavior_id in fti.behaviors
    True
    >>> "fhir_external_id" in catalog.indexes()
    True

A new index is empty, so reindex the Contact to search by it again:

    >>> contact.reindexObject()
    >>> brains = api.search(query, CONTACT_CATALOG)
    >>> [api.get_object(brain) for brain in brains] == [contact]
    True

Core upgrades that import the type information of `senaite.core` again
reset the behaviors of `Contact`, and contacts reindexed meanwhile lose their
external ID in the catalog. Simulate a site in this state:

    >>> setuphandlers.remove_behaviors(portal)
    >>> clear_index()
    >>> search_contact()
    False

The upgrade step 1002 assigns the behavior again and reindexes the external
IDs:

    >>> restore_contact_behavior(setup_tool)
    >>> behavior_id in fti.behaviors
    True
    >>> search_contact()
    True


After core upgrade steps
~~~~~~~~~~~~~~~~~~~~~~~~

The behavior is assigned again after every upgrade step of `senaite.core`,
and the external IDs are reindexed:

    >>> setuphandlers.remove_behaviors(portal)
    >>> clear_index()
    >>> notify(AfterUpgradeStepEvent(portal))
    >>> behavior_id in fti.behaviors
    True
    >>> search_contact()
    True

Nothing is done on sites where `senaite.fhir` is not installed:

    >>> version = setup_tool.getLastVersionForProfile(profile)
    >>> setup_tool.setLastVersionForProfile(profile, UNKNOWN)
    >>> setuphandlers.remove_behaviors(portal)
    >>> notify(AfterUpgradeStepEvent(portal))
    >>> behavior_id in fti.behaviors
    False

Restore the installed version and the behavior:

    >>> setup_tool.setLastVersionForProfile(profile, version)
    >>> setuphandlers.setup_behaviors(portal)


Uninstall
~~~~~~~~~

The behavior is removed from the `Contact` type on uninstall, while other
behaviors are kept:

    >>> behaviors = list(fti.behaviors)
    >>> setuphandlers.remove_behaviors(portal)
    >>> behavior_id in fti.behaviors
    False
    >>> list(fti.behaviors) == [b for b in behaviors if b != behavior_id]
    True

Types without behaviors (e.g. Archetypes) are skipped:

    >>> original = setuphandlers.BEHAVIORS
    >>> setuphandlers.BEHAVIORS = [("Client", [behavior_id])]
    >>> setuphandlers.remove_behaviors(portal)
    >>> setuphandlers.setup_behaviors(portal)
    >>> setuphandlers.BEHAVIORS = original

Restore the behavior:

    >>> setuphandlers.setup_behaviors(portal)
    >>> behavior_id in fti.behaviors
    True


Unique external ID within the Client
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Two Contacts of the same Client cannot have the same external ID, as the
`Practitioner` could not be matched to its Contact. The add and edit forms
validate it with an invariant of the behavior, whose context is the Client on
add, and the Contact on edit:

    >>> from z3c.form.validator import Data
    >>> from zope.i18n import translate
    >>> from zope.interface import Invalid

    >>> def validate(value, context):
    ...     data = Data(IExtendedContactBehavior,
    ...                 {"fhir_external_id": value}, context)
    ...     try:
    ...         IExtendedContactBehavior.validateInvariants(data)
    ...     except Invalid as error:
    ...         return translate(error.args[0])
    ...     return "valid"

A Client with a Contact that has an external ID:

    >>> unique = api.create(portal.clients, "Client",
    ...                     Name="Unique Lab", ClientID="UNQ")
    >>> anna = api.create(unique, "Contact",
    ...                   Firstname="Anna", Surname="Smith")
    >>> anna.setFHIRExternalID(u"PRACT-ANNA")
    >>> anna.reindexObject()

A new Contact cannot use it, with or without leading and trailing spaces:

    >>> print(validate(u"PRACT-ANNA", unique))
    External ID 'PRACT-ANNA' is already used by another contact of this
    client: Anna Smith
    >>> print(validate(u"  PRACT-ANNA ", unique))
    External ID 'PRACT-ANNA' is already used by another contact of this
    client: Anna Smith

But it can use another one, or none:

    >>> validate(u"PRACT-BOB", unique)
    'valid'
    >>> validate(None, unique)
    'valid'
    >>> validate(u"", unique)
    'valid'

The Contact that has it can be saved without changing it:

    >>> validate(u"PRACT-ANNA", anna)
    'valid'

But another Contact of the Client cannot be given it:

    >>> bob = api.create(unique, "Contact", Firstname="Bob", Surname="Jones")
    >>> print(validate(u"PRACT-ANNA", bob))
    External ID 'PRACT-ANNA' is already used by another contact of this
    client: Anna Smith

A Contact of another Client can have it:

    >>> other = api.create(portal.clients, "Client",
    ...                    Name="Other Lab", ClientID="OTH")
    >>> validate(u"PRACT-ANNA", other)
    'valid'
