# -*- coding: utf-8 -*-
{
    'name': "Purchase Synchronization",

    'summary': """
        Synchronize purchase with another Odoo database
        """,

    'description': """
        Transfer a delivery note to another Odoo database and insert it as a purchase request

    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','stock','purchase'],

    # always loaded
    'data': [
        'security/purchase_synchronization_security.xml',
        'security/ir.model.access.csv',
        'templates.xml',
        'wizard/purchase_synchronize.xml',        
        'views/purchase_synchronization.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}