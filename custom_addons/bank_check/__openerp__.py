# -*- coding: utf-8 -*-
{
    'name': "bank check",

    'summary': """
        list of bank check""",

    'description': """
        Banck check status
    """,

    'author': "Christine Confection",
    'website': "http://www.ChristineConfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Banking addons',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/bank_check_view.xml',
         'views/bank_check_sequence.xml',
          'security/bank_check_security.xml',
        'security/ir.model.access.csv',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}