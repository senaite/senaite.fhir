# -*- coding: utf-8 -*-

from bika.lims import api
from Products.GenericSetup.tool import UNKNOWN
from senaite.core.catalog import CONTACT_CATALOG
from senaite.core.setuphandlers import reindex_catalog_index
from senaite.fhir import logger
from senaite.fhir import PRODUCT_NAME
from senaite.fhir.setuphandlers import setup_behaviors
from senaite.fhir.setuphandlers import setup_catalogs


def is_installed():
    """Returns whether the default profile of senaite.fhir is installed.

    The browser layer is not checked, because the request has no layer when
    upgrades run from a script
    """
    setup = api.get_tool("portal_setup")
    profile = "{}:default".format(PRODUCT_NAME)
    return setup.getLastVersionForProfile(profile) != UNKNOWN


def afterUpgradeStepHandler(event):  # noqa CamelCase
    """Event handler executed after running an upgrade step of senaite.core

    Core upgrade steps that import the type information again reset the
    behaviors of Contact, so the FHIR external ID behavior is assigned again
    """
    if not is_installed():
        return

    logger.info("Run {}.afterUpgradeStepHandler ...".format(PRODUCT_NAME))
    portal = api.get_portal()

    # Setup catalogs
    setup_catalogs(portal)

    # Add behaviors
    setup_behaviors(portal)

    # Reindex the external IDs, lost by contacts reindexed without behavior
    catalog = api.get_tool(CONTACT_CATALOG)
    reindex_catalog_index(catalog, "fhir_external_id")

    logger.info("Run {}.afterUpgradeStepHandler [DONE]".format(PRODUCT_NAME))
