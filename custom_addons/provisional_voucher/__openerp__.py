# -*- coding: utf-8 -*-
{
    'name': "provisional_voucher",

    'summary': """
        Provisional voucher manager""",

    'description': """
            Create and print provisional voucher for cash management    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account'],

    # always loaded
    'data': [
        'security/provisional_voucher_security.xml',
        'security/ir.model.access.csv',
        'data/provisional_voucher_sequence.xml',
        'views/provisional_voucher_view.xml',
        'views/report.xml',
        'views/report_provisional_voucher.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}