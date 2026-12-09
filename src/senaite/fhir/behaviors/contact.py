# -*- coding: utf-8 -*-

from AccessControl import ClassSecurityInfo
from bika.lims import api
from plone.autoform.interfaces import IFormFieldProvider
from plone.supermodel import model
from Products.CMFCore import permissions
from senaite.core.catalog import CONTACT_CATALOG
from senaite.core.interfaces import IContact
from senaite.core.schema import TextLineField
from senaite.fhir import _
from zope.component import adapter
from zope.interface import implementer
from zope.interface import Invalid
from zope.interface import invariant
from zope.interface import provider


@provider(IFormFieldProvider)
class IExtendedContactBehavior(model.Schema):

    fhir_external_id = TextLineField(
        title=_(u"External ID"),
        description=_(
            u"Identifier assigned to this contact by the system of the "
            u"FHIR API consumer"
        ),
        required=False,
    )

    @invariant
    def validate_fhir_external_id(data):
        """Checks the external ID is not used by another Contact of the same
        Client, as the Practitioner could not be matched to its Contact
        """
        value = api.safe_unicode(data.fhir_external_id or u"").strip()
        if not value:
            return

        # the context is the Contact on edit, and the Client on add
        context = getattr(data, "__context__", None)
        if IContact.providedBy(context):
            uid = api.get_uid(context)
            client = api.get_parent(context)
        else:
            uid = None
            client = context
        if not client:
            return

        query = {
            "portal_type": "Contact",
            "fhir_external_id": value.encode("utf-8"),
            "path": {
                "query": api.get_path(client),
                "level": 0,
            },
        }
        brains = api.search(query, CONTACT_CATALOG)
        others = [brain for brain in brains if api.get_uid(brain) != uid]
        if others:
            raise Invalid(_(
                u"External ID '${external_id}' is already used by another "
                u"contact of this client: ${contacts}",
                mapping={
                    "external_id": value,
                    "contacts": u", ".join(sorted(
                        [api.safe_unicode(b.getFullname) for b in others])),
                }))


@implementer(IExtendedContactBehavior)
@adapter(IContact)
class ExtendedContact(object):

    security = ClassSecurityInfo()

    def __init__(self, context):
        self.context = context

    @security.protected(permissions.View)
    def getFHIRExternalID(self):
        accessor = self.context.accessor("fhir_external_id")
        return accessor(self.context)

    @security.protected(permissions.ModifyPortalContent)
    def setFHIRExternalID(self, value):
        mutator = self.context.mutator("fhir_external_id")
        mutator(self.context, value)

    fhir_external_id = property(getFHIRExternalID, setFHIRExternalID)


def getFHIRExternalID(self):
    behavior = IExtendedContactBehavior(self)
    return behavior.getFHIRExternalID()


def setFHIRExternalID(self, value):
    behavior = IExtendedContactBehavior(self)
    behavior.setFHIRExternalID(value)
