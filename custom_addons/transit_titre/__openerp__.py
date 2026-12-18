# -*- coding: utf-8 -*-
{
    'name': "transit_titre",

    'summary': """
        module to add transit titre for customer invoice""",

    'description': """
        module to add transit titre for customer invoice for tracking paiement titre
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','transit_cmc','account','account_voucher'],

    # always loaded
    'data': [
        'security/transit_titre_security.xml',
        'security/ir.model.access.csv',
        'views/transit_titre_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}