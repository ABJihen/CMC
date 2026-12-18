# -*- coding: utf-8 -*-
{
    'name': "delivery_carrier",

    'summary': """
        create carrier program
        select picking
        print carrier""",

    'description': """
        Create and print carrier program
    """,


    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock','recovery_program','stock_cmc'],

    # always loaded
    'data': [
        'security/delivery_carrier_security.xml',
        'security/ir.model.access.csv',
        'views/delivery_carrier_sequence.xml',
        'views/delivery_carrier_view.xml',
        'views/report.xml',
        'views/report_carrier_program.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}