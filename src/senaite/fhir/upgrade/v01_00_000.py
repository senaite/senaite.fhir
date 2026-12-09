# -*- coding: utf-8 -*-

from bika.lims import api
from senaite.core.catalog import CONTACT_CATALOG
from senaite.core.setuphandlers import reindex_catalog_index
from senaite.fhir import logger
from senaite.fhir.setuphandlers import setup_behaviors
from senaite.fhir.setuphandlers import setup_catalogs


def setup_contact_behavior(tool):
    """Add the behavior that extends Contact with the FHIR external ID,
    along with the catalog index to search contacts by it
    """
    logger.info("Setup Contact behavior ...")
    portal = api.get_portal()
    setup_behaviors(portal)
    setup_catalogs(portal)
    logger.info("Setup Contact behavior [DONE]")


def restore_contact_behavior(tool):
    """Assign the behavior that extends Contact with the FHIR external ID
    again, if missing, and reindex the external ID of contacts.

    Core upgrades that import the type information again reset the behaviors
    of Contact, and contacts reindexed meanwhile lose their external ID in
    the catalog
    """
    logger.info("Restore Contact behavior ...")
    portal = api.get_portal()
    setup_behaviors(portal)
    setup_catalogs(portal)
    catalog = api.get_tool(CONTACT_CATALOG)
    reindex_catalog_index(catalog, "fhir_external_id")
    logger.info("Restore Contact behavior [DONE]")
