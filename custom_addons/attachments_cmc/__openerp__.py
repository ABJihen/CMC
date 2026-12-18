# -*- coding: utf-8 -*-
{
    'name': "attachments_cmc",

    'summary': """
        Add 'attachment_ids' field to specific object
        """,

    'description': """
        Add 'attachment_ids' field to object in order to search objects with or without attachments.
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'stock'],
}