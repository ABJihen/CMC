# -*- coding: utf-8 -*-
{
    'name': "sale_declaration",

    'summary': """
        Declaration transit""",

    'description': """
        Module pour la gestion des declaration de vente
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','transit_titre'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'templates.xml',
        'views/sale_declaration.xml',
        'views/transit_titre.xml',
        'views/invoice.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}