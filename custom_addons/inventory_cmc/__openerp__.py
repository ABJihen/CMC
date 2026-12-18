# -*- coding: utf-8 -*-
{
    'name': "inventory_cmc",

    'summary': """
        fill inventory by categ and loc_rack""",

    'description': """
       import inventory by barcode
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['stock','account_invoice_currency'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/inventory_cmc_view.xml',
        'templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}