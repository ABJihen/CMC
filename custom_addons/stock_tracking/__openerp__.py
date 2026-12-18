# -*- coding: utf-8 -*-
{
    'name': "Stock Tracking",

    'summary': """
        Detailed stock tracking
        """,

    'description': """
        Stock tracking with additional information
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','product_cmc'],

    # always loaded
    'data': [
        'security/stock_tracking.xml',
        'security/ir.model.access.csv',
        'templates.xml',
        'views/stock_tracking_view.xml',
        'wizard/stock_tracking_wizard.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}