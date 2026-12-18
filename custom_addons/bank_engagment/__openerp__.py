# -*- coding: utf-8 -*-
{
    'name': "bank_engagment",

    'summary': """
        manage bank engagment""",

    'description': """
        manage bank engagment
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','calendar', 'report_xls'],

    # always loaded
    'data': [
        'security/bank_engagment_security.xml',
        'security/ir.model.access.csv',
        'report/bank_engagment_list_xls.xml',
        'wizard/bank_engagment_paid.xml',
        'views/bank_engagment.xml',
        'views/bank_engagment_sequence.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}