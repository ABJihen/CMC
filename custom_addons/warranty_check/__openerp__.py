# -*- coding: utf-8 -*-
{
    'name': "warranty_check",

    'summary': """
        create validate or return warrenty check""",

    'description': """
       manage warranty check
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','mail','account'],

    # always loaded
    'data': [
        'security/warranty_check_security.xml',
        'security/ir.model.access.csv',
        'views/warranty_check_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}