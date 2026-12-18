# -*- coding: utf-8 -*-
{
    'name': "currency_cmc",

    'summary': """
       add sale currency""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', "mail"],

    # always loaded
    'data': [
        'security/currency_cmc_security.xml',
        'security/ir.model.access.csv',
        'templates.xml',
        'views/currency_cmc_view.xml'
        
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}